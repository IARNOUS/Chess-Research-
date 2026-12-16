"""Aggregate-only, append-only PGN checkpoints. Requires Python 3.12."""
import argparse,csv,gzip,hashlib,json,shutil,subprocess,sys,tempfile
from collections import Counter
from pathlib import Path
FILES=("counts.csv","hist.csv","tags.tsv","audit_result.txt","extended_hist.csv","control_counts.csv")
def run(*args):subprocess.run(args,check=True)
def sha(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def load(p):return json.loads(p.read_text())
def save(p,d):p.write_text(json.dumps(d,sort_keys=True,indent=2)+"\n")
def parts(store):
    out=[]
    for p in sorted(store.glob("part-*")):
        m=load(p/"manifest.json")
        if p.name!=f"part-{len(out):06d}" or m["index"]!=len(out) or m["start"]!=(out[-1][1]["end"] if out else 0) or m["end"]<=m["start"]:
            raise ValueError("Noncontiguous checkpoint")
        if set(m["files"])!={n+".gz" for n in FILES}:raise ValueError("Unexpected files")
        for n,h in m["files"].items():
            if sha(p/n)!=h:raise ValueError(f"Corrupt checkpoint {p/n}")
        out.append((p,m))
    return out
def push(store,branch,message,*paths):
    if branch:
        run("git","-C",str(store),"add",*paths)
        run("git","-C",str(store),"commit","-m",message)
        run("git","-C",str(store),"push","origin",f"HEAD:refs/heads/{branch}")
def publish(store,pending,branch):
    m=load(pending/"manifest.json")
    dest=store/f'part-{m["index"]:06d}'
    if dest.exists() or (store/"complete.json").exists():raise ValueError("Refusing overwrite")
    shutil.move(str(pending),str(dest))
    push(store,branch,f'Checkpoint games {m["start"]+1}-{m["end"]}',dest.name,"identity.json")
    print(f'DURABLE CHECKPOINT: games {m["start"]+1:,}–{m["end"]:,}',flush=True)
def extract(a):
    store=Path(a.store).resolve();pending=Path(a.pending).resolve()
    store.mkdir(parents=True,exist_ok=True)
    if pending.exists():shutil.rmtree(pending)
    ident=dict(schema=2,source=a.source,batch=a.batch,parser=sha(Path("src/parse_extended.cpp")),audit=sha(Path("src/audit_extended.py")),checkpoint=sha(Path(__file__)))
    ip=store/"identity.json"
    if ip.exists():
        if load(ip)!=ident:raise ValueError("Checkpoint identity changed")
    else:save(ip,ident)
    old=parts(store)
    if (store/"complete.json").exists():raise ValueError("Already complete")
    index=start=count=0;active=False;proc=tmp=None
    digest=hashlib.sha256();buf=bytearray()
    def begin():
        nonlocal proc,tmp,digest,buf
        digest=hashlib.sha256();buf=bytearray()
        if index<len(old):return
        tmp=Path(tempfile.mkdtemp(prefix="pgn-batch-"))
        proc=subprocess.Popen([str(Path(a.parser).resolve()),str(tmp)],stdin=subprocess.PIPE)
    def feed(line):
        digest.update(line)
        if proc is not None:
            buf.extend(line)
            if len(buf)>=1048576:proc.stdin.write(buf);buf.clear()
    def finish(final):
        nonlocal index,start,count,proc,tmp
        end=start+count
        if index<len(old):
            m=old[index][1]
            if (m["start"],m["end"],m["pgn_sha256"])!=(start,end,digest.hexdigest()):raise ValueError("Replay prefix mismatch")
            print(f"Verified previous checkpoint through {end:,}",flush=True)
        else:
            if proc is None:raise ValueError("Missing parser")
            proc.stdin.write(buf);proc.stdin.close()
            if proc.wait()!=0:raise RuntimeError("Parser failed")
            with (tmp/"counts.csv").open() as f:
                counts={r["stage"]:int(r["count"]) for r in csv.DictReader(f)}
            if counts["all"]!=count:raise ValueError("Batch count mismatch")
            run(sys.executable,"src/audit_extended.py",str(tmp))
            if (tmp/"audit_result.txt").read_text().strip()!=f"Parser audit passed: {min(count,20000)} games":raise ValueError("Audit count mismatch")
            pending.mkdir(parents=True,exist_ok=False);checks={}
            for n in FILES:
                dest=pending/(n+".gz")
                with (tmp/n).open("rb") as inp,dest.open("wb") as raw,gzip.GzipFile(fileobj=raw,mode="wb",mtime=0) as gz:
                    shutil.copyfileobj(inp,gz)
                checks[dest.name]=sha(dest)
            save(pending/"manifest.json",dict(index=index,start=start,end=end,pgn_sha256=digest.hexdigest(),parser_binary_sha=sha(Path(a.parser)),files=checks))
            shutil.rmtree(tmp);proc=tmp=None
            if not final:publish(store,pending,a.branch)
        start=end;count=0;index+=1
    try:
        for line in sys.stdin.buffer:
            if line.startswith(b"[Event "):
                if active and count==a.batch:finish(False);active=False
                if not active:begin();active=True
                count+=1
            if active:feed(line)
            elif line.strip():raise ValueError("Unexpected PGN preamble")
        if not active:raise ValueError("Empty input")
        finish(True)
        if index<len(old):raise ValueError("Stream shorter than checkpoints")
        save(Path(a.receipt),dict(total=start,parts=index,source=a.source))
    finally:
        if proc is not None and proc.poll() is None:proc.kill();proc.wait()
        if tmp is not None and tmp.exists():shutil.rmtree(tmp)
def finalize(a):
    store=Path(a.store);pending=Path(a.pending);rec=load(Path(a.receipt));digest=Path(a.digest).read_text().split()[0]
    if len(digest)!=64 or any(c not in "0123456789abcdef" for c in digest):raise ValueError("Invalid archive digest")
    if a.expected and digest.lower()!=a.expected.lower():raise ValueError("Archive checksum mismatch")
    if rec["source"]!=load(store/"identity.json")["source"]:raise ValueError("Source mismatch")
    if pending.exists():publish(store,pending,a.branch)
    ps=parts(store)
    if len(ps)!=rec["parts"] or ps[-1][1]["end"]!=rec["total"]:raise ValueError("Incomplete coverage")
    save(store/"complete.json",dict(**rec,compressed_sha256=digest,reference_checksum_verified=bool(a.expected)))
    push(store,a.branch,"Mark full stream complete","complete.json")
def merge(a):
    store=Path(a.store);out=Path(a.out);out.mkdir(parents=True,exist_ok=True)
    rec=load(store/"complete.json");ps=parts(store)
    if len(ps)!=rec["parts"] or ps[-1][1]["end"]!=rec["total"]:raise ValueError("Incomplete archive")
    counts=Counter();hist=Counter();gap=Counter();tags=Counter();ext=Counter();extgap=Counter();controls=Counter()
    extfields=["control","rating","gap","equal","cause","result","plies"]
    fields=["rating","gap","equal","termination","result","plies"]
    for p,m in ps:
        with gzip.open(p/"counts.csv.gz","rt") as f:
            for r in csv.DictReader(f):counts[r["stage"]]+=int(r["count"])
        with gzip.open(p/"hist.csv.gz","rt") as f:
            for r in csv.DictReader(f):
                key=tuple(r[k] for k in fields);hist[key]+=int(r["count"]);gap[key]+=int(r["gap_sum"])
        with gzip.open(p/"extended_hist.csv.gz","rt") as f:
            for r in csv.DictReader(f):
                key=tuple(r[k] for k in extfields);ext[key]+=int(r["count"]);extgap[key]+=int(r["gap_sum"])
        with gzip.open(p/"control_counts.csv.gz","rt") as f:
            for r in csv.DictReader(f):controls[r["control"],r["stage"],r["cause"]]+=int(r["count"])
        with gzip.open(p/"tags.tsv.gz","rt") as f:
            for r in csv.DictReader(f,delimiter="\t"):tags[r["type"],r["value"]]+=int(r["count"])
    if counts["all"]!=rec["total"]:raise ValueError("Merged total mismatch")
    with (out/"counts.csv").open("w",newline="") as f:
        w=csv.writer(f);w.writerow(["stage","count"]);w.writerows(counts.items())
    with (out/"hist.csv").open("w",newline="") as f:
        w=csv.writer(f);w.writerow(fields+["count","gap_sum"])
        for k in sorted(hist):w.writerow([*k,hist[k],gap[k]])
    bycause=Counter()
    for k,n in ext.items():bycause[k[0],k[4]]+=n
    for (tc,stage,cause),n in controls.items():
        if stage=="histogram" and bycause[tc,cause]!=n:raise ValueError("Extended histogram count mismatch")
        if stage=="eligible" and n!=sum(controls[tc,s,cause] for s in ("histogram","missing_rating","gap_ge_1000","unknown_result")):raise ValueError("Extended eligibility mismatch")
    with (out/"extended_hist.csv").open("w",newline="") as f:
        w=csv.writer(f);w.writerow(extfields+["count","gap_sum"])
        for k in sorted(ext):w.writerow([*k,ext[k],extgap[k]])
    with (out/"control_counts.csv").open("w",newline="") as f:
        w=csv.writer(f);w.writerow(["control","stage","cause","count"])
        for k,n in sorted(controls.items()):w.writerow([*k,n])
    with (out/"tags.tsv").open("w",newline="") as f:
        w=csv.writer(f,delimiter="\t");w.writerow(["type","value","count"])
        for k,n in sorted(tags.items()):w.writerow([*k,n])
    with gzip.open(ps[0][0]/"audit_result.txt.gz","rt") as f:(out/"audit_result.txt").write_text(f.read())
    (out/"stream.sha256").write_text(rec["compressed_sha256"]+"  -\n")
    (out/"source_url.txt").write_text(rec["source"]+"\n")
    save(out/"checkpoint_manifest.json",rec)
    print(f'Merged {len(ps)} batches, {counts["all"]:,} games')
def main():
    p=argparse.ArgumentParser();p.add_argument("action",choices=["extract","finalize","merge"])
    p.add_argument("--store",required=True);p.add_argument("--pending",default="out/pending")
    p.add_argument("--receipt",default="out/receipt.json");p.add_argument("--digest",default="out/stream.sha256")
    p.add_argument("--expected",default="");p.add_argument("--branch",default="")
    p.add_argument("--parser",default="build/parse_extended");p.add_argument("--source",default="")
    p.add_argument("--batch",type=int,default=2000000);p.add_argument("--out",default="out")
    a=p.parse_args()
    if a.batch<1:raise ValueError("Invalid batch size")
    globals()[a.action](a)
if __name__=="__main__":main()
