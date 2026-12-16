"""Bounded live check: one-byte plan probe plus two 8 MiB requests (one initial, one verify reuse; latter local only)."""
import json,sys,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from range_archive import probe,download,verify,write
URL="https://database.lichess.org/standard/lichess_db_standard_rated_2026-11.pgn.zst"
d=Path("probe")
if "--restore" in sys.argv:
    p=json.loads((d/"plan.json").read_text())
    f=verify(p,0,d)
    print("Cross-runner artifact restore verified",f.stat().st_size,"bytes")
else:
    t=time.monotonic();p=probe(URL,8*1024*1024);write(d/"plan.json",p)
    print("Archive bytes",p["size"],"validator type",p["validator"]["header"],"512 MiB chunk count",(p["size"]+512*1024*1024-1)//(512*1024*1024),flush=True)
    download(p,0,d)
    download(p,0,d)
    print("8 MiB live download plus local verification seconds",round(time.monotonic()-t,2),flush=True)
