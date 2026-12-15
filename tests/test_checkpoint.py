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
    base=[sys.executable,"src/checkpoint.py"]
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
    call("build/parse",str(direct),data=pgn)
    for name in ["counts.csv","hist.csv","tags.tsv"]:
        assert sorted((out/name).read_text().splitlines())==sorted((direct/name).read_text().splitlines()),name
    call(sys.executable,"tests/check.py",str(out))
print("Durable push/restore, replay, mismatch rejection, checksum gating and exact merge passed")
