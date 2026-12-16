"""Synthetic partial run, replay, checksum gating, and exact merge."""
import hashlib,subprocess,sys,tempfile
from pathlib import Path
def call(*a,data=None,ok=True):
    r=subprocess.run(a,input=data,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    assert (r.returncode==0)==ok,(a,r.stdout.decode(),r.stderr.decode())
    return r
pgn=Path("tests/smoke.pgn").read_bytes()
with tempfile.TemporaryDirectory() as tmp:
    p=Path(tmp);store=p/"store";pending=p/"pending";receipt=p/"receipt";digest=p/"digest";out=p/"out"
    # A local bare remote simulates durable push/restore across runner loss.
    remote=p/"remote.git"
    call("git","init","--bare",str(remote))
    call("git","init",str(store))
    call("git","-C",str(store),"config","user.name","Test")
    call("git","-C",str(store),"config","user.email","test@example.invalid")
    call("git","-C",str(store),"remote","add","origin",str(remote))
    base=[sys.executable,"src/checkpoint_extended.py"]
    args=["--store",str(store),"--pending",str(pending),"--receipt",str(receipt),"--digest",str(digest),"--source","synthetic","--batch","2","--out",str(out),"--branch","checkpoint-test"]
    events=[i for i in range(len(pgn)) if pgn.startswith(b"[Event ",i)]
    call(*base,"extract",*args,data=pgn[:events[3]])
    assert (store/"part-000000").exists() and not (store/"complete.json").exists()
    assert pending.exists()
    # Lose the original worktree, restore only the remote checkpoint.
    import shutil
    shutil.rmtree(store)
    call("git","clone","--branch","checkpoint-test",str(remote),str(store))
    call("git","-C",str(store),"config","user.name","Test")
    call("git","-C",str(store),"config","user.email","test@example.invalid")
    call(*base,"extract",*args,data=pgn.replace(b"SyntheticWhite",b"ChangedWhite",1),ok=False)
    call(*base,"extract",*args,data=pgn)
    digest.write_text(hashlib.sha256(pgn).hexdigest()+"  -\n")
    call(*base,"finalize",*args,"--expected","0"*64,ok=False)
    assert not (store/"complete.json").exists()
    call(*base,"finalize",*args,"--expected",hashlib.sha256(pgn).hexdigest())
    call(*base,"merge",*args)
    direct=p/"direct";direct.mkdir()
    call("build/parse_extended",str(direct),data=pgn)
    for name in ["counts.csv","hist.csv","tags.tsv","extended_hist.csv","control_counts.csv"]:
        assert sorted((out/name).read_text().splitlines())==sorted((direct/name).read_text().splitlines()),name
    call(sys.executable,"tests/check.py",str(out))
print("Durable push/restore, replay, mismatch rejection, checksum gating and exact merge passed")

# Extended controls and cause labels; legal-board audit independent of SAN suffix.
import csv
extra=b"""
[Event "Rated Blitz game"]
[White "A"]
[Black "B"]
[Result "0-1"]
[WhiteElo "1800"]
[BlackElo "2200"]
[TimeControl "180+2"]
[Termination "Normal"]

1. e4 e5 0-1

[Event "Rated Rapid game"]
[White "A"]
[Black "B"]
[Result "1/2-1/2"]
[WhiteElo "1600"]
[BlackElo "1600"]
[TimeControl "600+5"]
[Termination "Time forfeit"]

1. e4 e5 1/2-1/2

[Event "Rated Rapid game"]
[White "A"]
[Black "B"]
[Result "1/2-1/2"]
[WhiteElo "1600"]
[BlackElo "1600"]
[TimeControl "600+0"]
[Termination "Normal"]

1. e4 e5 1/2-1/2
"""
with tempfile.TemporaryDirectory() as tmp:
    p=Path(tmp)
    call("build/parse_extended",tmp,data=pgn+b"\n"+extra)
    call(sys.executable,"src/audit_extended.py",tmp)
    with (p/"extended_hist.csv").open() as f:rows=list(csv.DictReader(f))
    got={(r["control"],r["cause"],r["gap"]) for r in rows}
    assert got=={("180+0","checkmate","-25"),("180+0","clock","0"),("180+2","normal_decisive_nonmate","-400"),("600+5","clock","0"),("600+0","board_draw","0")},got
    call(sys.executable,"tests/check.py",tmp,ok=False) # legacy all-game counts change
print("Extended time controls and independently audited terminal cause tests passed")
