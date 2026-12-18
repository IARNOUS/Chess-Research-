"""Probe archived first chunk without exposing players, game IDs, or PGNs."""
import collections, json, re, subprocess, sys
from pathlib import Path
from urllib.parse import urlsplit
sys.path.insert(0, "src")
import range_archive as ra

run, month = sys.argv[1:3]
root=Path("probe")
root.mkdir()
repo=__import__("os").environ["GITHUB_REPOSITORY"]
subprocess.run(["gh","run","download",run,"--repo",repo,"--name","archive-plan","--dir",str(root)],check=True)
p=ra.read(root/"archive_plan.json")
ra.check_plan(p)
assert p["url"].endswith(f"2026-{month}.pgn.zst")
subprocess.run(["gh","run","download",run,"--repo",repo,"--name",ra.name(p,0),"--dir",str(root/"chunk")],check=True)
f=ra.verify(p,0,root/"chunk")
tag=re.compile(r'^\[([A-Za-z0-9_]+) "(.*)"\]$')
def form(value):
    if value is None:return "missing"
    if value in ("","?","-"):return "empty_or_placeholder"
    u=urlsplit(value)
    if u.scheme in ("http","https") and u.netloc.lower() in ("lichess.org","www.lichess.org"):
        parts=u.path.strip("/").split("/") if u.path.strip("/") else []
        shape=[]
        for part in parts:
            if part in ("white","black"):shape.append(part)
            else:shape.append(f"{len(part)}:{'base62' if re.fullmatch(r'[A-Za-z0-9]+',part) else 'other'}")
        return f"{u.scheme}://{u.netloc}/"+"/".join(shape)+f";query={bool(u.query)};fragment={bool(u.fragment)}"
    if re.fullmatch(r"[A-Za-z0-9]+",value):return f"bare:{len(value)}:base62"
    return f"other:length={len(value)}"
counts=collections.Counter()
keys=collections.Counter()
first={}
records=0
tags=None
proc=subprocess.Popen(["zstd","-dc",str(f)],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL)
try:
    for b in proc.stdout:
        s=b.decode("utf-8",errors="strict").strip()
        m=tag.fullmatch(s)
        if not m:continue
        k,v=m.groups()
        if k=="Event":
            if tags is not None:
                records+=1
                counts[form(tags.get("Site"))]+=1
                keys.update(tags.keys())
                if records in (2,26):first[records]={"site_shape":form(tags.get("Site")),"tags":sorted(tags)}
                if records==20000:break
            tags={}
        if tags is not None:tags[k]=v
finally:
    proc.stdout.close()
    proc.terminate()
    proc.wait()
assert records==20000
result={"month":month,"records":records,"site_shapes":dict(counts),"tag_counts":dict(keys),"failure_positions":first}
(root/"site_probe.json").write_text(json.dumps(result,indent=2)+"\n")
print(json.dumps(result,indent=2))
