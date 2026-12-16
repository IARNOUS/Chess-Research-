"""Verified compressed byte-range spool. No arbitrary Zstandard seeking."""
import argparse, hashlib, json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path
from urllib.request import Request, urlopen

CHUNK=512*1024*1024
def digest(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def read(p):return json.loads(p.read_text())
def write(p,d):
    p.parent.mkdir(parents=True,exist_ok=True)
    tmp=p.with_suffix(".tmp");tmp.write_text(json.dumps(d,sort_keys=True)+"\n");os.replace(tmp,p)
def request(url,start,end,validator=None):
    headers={"Range":f"bytes={start}-{end}","Accept-Encoding":"identity","User-Agent":"ChessResearch/1.0 (range checkpoint)"}
    if validator:headers["If-Range"]=validator["value"]
    return urlopen(Request(url,headers=headers),timeout=90)
def range_info(r,start,end,total=None):
    m=re.fullmatch(r"bytes (\d+)-(\d+)/(\d+)",r.headers.get("Content-Range",""))
    if r.status!=206 or not m:raise ValueError("Server did not honor byte range")
    a,b,n=map(int,m.groups())
    if (a,b)!=(start,end) or (total is not None and n!=total) or n<=end:raise ValueError("Incorrect range or archive length")
    if r.headers.get("Content-Encoding","identity").lower()!="identity":raise ValueError("Unexpected HTTP content encoding")
    return n
def probe(url,chunk=CHUNK):
    if chunk<1:raise ValueError("Invalid chunk size")
    with request(url,0,0) as r:
        size=range_info(r,0,0)
        etag=r.headers.get("ETag");modified=r.headers.get("Last-Modified")
        if etag and not etag.startswith("W/"):v={"header":"ETag","value":etag}
        elif modified:v={"header":"Last-Modified","value":modified}
        else:raise ValueError("No stable HTTP validator; refusing independent ranges")
        if len(r.read(2))!=1:raise ValueError("Invalid probe length")
    base={"schema":1,"url":url,"size":size,"chunk":chunk,"validator":v}
    base["id"]=hashlib.sha256(json.dumps(base,sort_keys=True).encode()).hexdigest()
    return base
def check_plan(p):
    q=dict(p);h=q.pop("id")
    if hashlib.sha256(json.dumps(q,sort_keys=True).encode()).hexdigest()!=h:raise ValueError("Plan hash mismatch")
    if p["schema"]!=1 or p["size"]<=0 or p["chunk"]<=0:raise ValueError("Invalid plan")
def indices(p):return range((p["size"]+p["chunk"]-1)//p["chunk"])
def bounds(p,i):
    if i not in indices(p):raise ValueError("Invalid chunk index")
    return i*p["chunk"],min((i+1)*p["chunk"],p["size"])-1
def name(p,i):return f'raw-{p["id"]}-{i:04d}'
def verify(p,i,d):
    start,end=bounds(p,i)
    m=read(d/"chunk.json")
    if (m["plan_id"],m["index"],m["start"],m["end"])!=(p["id"],i,start,end):raise ValueError("Chunk manifest mismatch")
    f=d/"chunk.zstpart"
    if f.stat().st_size!=end-start+1 or digest(f)!=m["sha256"]:raise ValueError("Chunk checksum or length mismatch")
    return f
def download(p,i,d):
    check_plan(p);d.mkdir(parents=True,exist_ok=True)
    if (d/"chunk.json").exists():
        verify(p,i,d);print(f"Verified existing chunk {i}",flush=True);return
    start,end=bounds(p,i);tmp=d/"chunk.partial";h=hashlib.sha256();n=0
    try:
        with request(p["url"],start,end,p["validator"]) as r,tmp.open("wb") as f:
            range_info(r,start,end,p["size"])
            v=p["validator"]
            if r.headers.get(v["header"])!=v["value"]:raise ValueError("Archive validator changed")
            while block:=r.read(1024*1024):
                n+=len(block)
                if n>end-start+1:raise ValueError("Overlong range")
                f.write(block);h.update(block)
            f.flush();os.fsync(f.fileno())
        if n!=end-start+1:raise ValueError("Truncated range")
        os.replace(tmp,d/"chunk.zstpart")
        write(d/"chunk.json",dict(plan_id=p["id"],index=i,start=start,end=end,sha256=h.hexdigest()))
        print(f"Saved chunk {i}: {n:,} compressed bytes",flush=True)
    finally:
        tmp.unlink(missing_ok=True)
def gh(*a):return subprocess.check_output(["gh",*a],text=True)
def available(repo,run):
    if not run.isdecimal():raise ValueError("Invalid run ID")
    return set(gh("api","--paginate",f"repos/{repo}/actions/runs/{run}/artifacts?per_page=100","--jq",".artifacts[] | select(.expired == false) | .name").splitlines())
def sources(p,repo,runs):
    result={}
    for run in runs:
        for n in available(repo,run):result.setdefault(n,run)
    return {i:result[name(p,i)] for i in indices(p) if name(p,i) in result}
def stream(p,root=None,repo=None,runs=None):
    check_plan(p);seen=0
    if root is None:lookup=sources(p,repo,runs)
    for i in indices(p):
        if root is not None:
            f=verify(p,i,root/name(p,i))
            with f.open("rb") as r:shutil.copyfileobj(r,sys.stdout.buffer,1024*1024)
            seen+=f.stat().st_size
        else:
            if i not in lookup:raise ValueError(f"Missing artifact chunk {i}")
            with tempfile.TemporaryDirectory() as td:
                d=Path(td)
                subprocess.run(["gh","run","download",lookup[i],"--repo",repo,"--name",name(p,i),"--dir",td],check=True,stdout=sys.stderr)
                f=verify(p,i,d)
                with f.open("rb") as r:shutil.copyfileobj(r,sys.stdout.buffer,1024*1024)
                seen+=f.stat().st_size
        print(f"Verified compressed bytes streamed: {seen:,}/{p['size']:,}",file=sys.stderr,flush=True)
    if seen!=p["size"]:raise ValueError("Stream length mismatch")
    sys.stdout.buffer.flush()
def main():
    a=argparse.ArgumentParser()
    a.add_argument("action",choices=["plan","fetch","fetch-all","stream","matrix"])
    a.add_argument("--url");a.add_argument("--plan",required=True);a.add_argument("--root")
    a.add_argument("--index",type=int);a.add_argument("--chunk",type=int,default=CHUNK)
    a.add_argument("--repo");a.add_argument("--runs",default="")
    x=a.parse_args();path=Path(x.plan);runs=[r.strip() for r in x.runs.split(",") if r.strip()]
    if x.action=="plan":
        p=probe(x.url,x.chunk)
        if path.exists() and read(path)!=p:raise ValueError("Existing spool is a different archive")
        write(path,p);print(json.dumps(p));return
    p=read(path);check_plan(p)
    if x.action=="matrix":
        have=sources(p,x.repo,runs)
        missing=[i for i in indices(p) if i not in have]
        if len(missing)>256:raise ValueError("Matrix limit; increase chunk size")
        with open(os.environ["GITHUB_OUTPUT"],"a") as f:
            f.write("matrix="+json.dumps({"index":missing})+"\n")
            f.write(f"missing={len(missing)}\nplan_id={p['id']}\n")
    elif x.action=="stream":stream(p,Path(x.root) if x.root else None,x.repo,runs)
    elif x.action=="fetch":download(p,x.index,Path(x.root))
    else:
        for i in indices(p):download(p,i,Path(x.root)/name(p,i))
if __name__=="__main__":main()
