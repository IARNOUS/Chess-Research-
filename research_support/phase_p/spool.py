"""Bounded, retryable, checksum-verified local spool; raw data never uploaded."""
import sys,time,shutil,json
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,"src")
import range_archive as ra

def fetch(plan,i,root):
    d=root/ra.name(plan,i)
    for attempt in range(6):
        try:
            ra.download(plan,i,d)
            f=ra.verify(plan,i,d)
            return d,f
        except Exception as e:
            print(f"range {i} attempt {attempt+1}: {type(e).__name__}: {e}",file=sys.stderr,flush=True)
            shutil.rmtree(d,ignore_errors=True)
            if attempt==5:raise
            time.sleep(min(60,2**(attempt+1)))
def main():
    action,planpath,root=sys.argv[1:4]
    root=Path(root);plan=ra.read(Path(planpath));ra.check_plan(plan)
    if action=='first':fetch(plan,0,root);return
    if action!='stream':raise ValueError(action)
    allidx=list(ra.indices(plan));pending={};seen=0;manifests=[]
    # ra.download prints to stdout; preserve stdout exclusively for compressed data.
    import contextlib
    output=sys.stdout.buffer
    with contextlib.redirect_stdout(sys.stderr),ThreadPoolExecutor(max_workers=2) as pool:
        for i in allidx[:2]:pending[i]=pool.submit(fetch,plan,i,root)
        for i in allidx:
            d,f=pending.pop(i).result()
            manifest=ra.read(d/'chunk.json')
            with f.open('rb') as src:shutil.copyfileobj(src,output,1024*1024)
            seen+=f.stat().st_size;manifests.append(manifest)
            shutil.rmtree(d)
            if i+2<len(allidx):pending[i+2]=pool.submit(fetch,plan,i+2,root)
            print(f"Verified streamed bytes: {seen:,}/{plan['size']:,}",file=sys.stderr,flush=True)
        output.flush()
    assert seen==plan['size']
    ra.write(root/'range_manifest.json',manifests)
if __name__=='__main__':main()
