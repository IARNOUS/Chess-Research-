"""Verify a prefix from the pinned first compressed chunk, no raw records retained."""
import collections, csv, json, os, re, struct, subprocess, sys, tempfile
from pathlib import Path
sys.path.insert(0,"src")
import range_archive as ra

CTRLS=["60+0","180+0","180+2","300+0","600+0","600+5"]
N=20000
run,month=sys.argv[1:3]
repo=os.environ["GITHUB_REPOSITORY"]
P=Path("research_support/phase_o")
out=Path("preflight-results")
out.mkdir(exist_ok=True)
with tempfile.TemporaryDirectory() as td:
    root=Path(td)
    subprocess.run(["gh","run","download",run,"--repo",repo,"--name","archive-plan","--dir",td],check=True)
    plan=ra.read(root/"archive_plan.json")
    ra.check_plan(plan)
    assert plan["url"].endswith(f"2026-{month}.pgn.zst")
    subprocess.run(["gh","run","download",run,"--repo",repo,"--name",ra.name(plan,0),"--dir",str(root/"chunk")],check=True)
    f=ra.verify(plan,0,root/"chunk")
    sample=root/"sample.pgn"
    proc=subprocess.Popen(["zstd","-dc",str(f)],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL)
    n=0
    forms=collections.Counter()
    prefixes=set()
    site=re.compile(rb'^\[Site "https://lichess\.org/([A-Za-z0-9]{4}/)?([A-Za-z0-9]{8})"\]\s*$')
    try:
        with sample.open("wb") as dst:
            for line in proc.stdout:
                if line.startswith(b"[Event "):
                    if n==N:break
                    n+=1
                if line.startswith(b"[Site "):
                    m=site.fullmatch(line)
                    if not m:forms["other"]+=1
                    elif m.group(1)==b"game/":forms["literal_game_route"]+=1
                    elif m.group(1):
                        forms["four_char_namespace"]+=1
                        prefixes.add(m.group(1))
                    else:forms["bare_eight"]+=1
                if n:dst.write(line)
    finally:
        proc.stdout.close()
        proc.terminate()
        proc.wait()
    assert n==N and sum(forms.values())==N and forms["other"]==0,(n,forms)
    extractor=root/"gradient_extract"
    original=root/"original"
    subprocess.run(["g++","-std=c++17","-O3",str(P/"gradient_extract.cpp"),"-o",str(extractor)],check=True)
    subprocess.run([str(extractor),"--test-site-ids"],check=True)
    subprocess.run(["g++","-std=c++17","-O3",str(P/"src/parse_extended.cpp"),"-o",str(original)],check=True)
    player_dir=root/"players";player_dir.mkdir()
    hist_dir=root/"hist";hist_dir.mkdir()
    with sample.open("rb") as stdin:
        p=subprocess.run([str(extractor),str(player_dir)],stdin=stdin,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,check=True,text=True)
    rec=json.loads(next(l.removeprefix("REPLAY_RECEIPT ") for l in p.stderr.splitlines() if l.startswith("REPLAY_RECEIPT ")))
    assert rec["raw"]==N and rec["selected"]>0
    with sample.open("rb") as stdin:
        subprocess.run([str(original),str(hist_dir)],stdin=stdin,stdout=subprocess.DEVNULL,check=True)
    with (hist_dir/"counts.csv").open() as fcsv:
        orig_counts={row["stage"]:int(row["count"]) for row in csv.DictReader(fcsv)}
    assert orig_counts["all"]==N
    expected=collections.Counter()
    with (hist_dir/"extended_hist.csv").open() as fcsv:
        for row in csv.DictReader(fcsv):
            r,g,t=int(row["rating"]),int(row["gap"]),(int(row["plies"])+1)//2
            c=row["control"];cause=row["cause"];res=row["result"]
            if c not in CTRLS or not 800<=r<=2199 or not -100<=g<=99 or res not in ("1-0","0-1") or cause not in ("clock","checkmate","normal_decisive_nonmate"):continue
            if 11<=t<=20:j=0
            elif 41<=t<=50:j=1
            else:continue
            k=((((r-800)//200*8+(g+100)//25)*2+j)*2+int(cause=="clock"))
            expected[(CTRLS.index(c),k,int(res=="1-0"))]+=int(row["count"])
    actual=collections.Counter()
    for i in range(6):
        data=(player_dir/f"control-{i}.bin").read_bytes()
        for a,b,k,y,pad in struct.iter_unpack("<IIHBB",data):
            assert 0<a<=rec["players"] and 0<b<=rec["players"] and a!=b and k<224 and y in (0,1) and pad==0
            actual[(i,k,y)]+=1
    assert actual==expected and sum(actual.values())==rec["selected"],"sample histogram mismatch"
    # Replay the exact same sample twice: genuine duplicate selected records must abort.
    dup=root/"duplicate";dup.mkdir()
    result=subprocess.run([str(extractor),str(dup)],input=sample.read_bytes()*2,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
    assert result.returncode!=0 and b"duplicated selected game" in result.stderr,"real duplicate failed to trigger guard"
    report={"archive_month":month,"complete_sample_games":N,"selected":rec["selected"],
        "site_formats":dict(forms),"other_namespace_distinct_count":len(prefixes),
        "exact_histogram_matched":True,"duplicate_replay_rejected":True,"source_chunk_verified":True}
    (out/"sample_check.json").write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps(report,indent=2))
