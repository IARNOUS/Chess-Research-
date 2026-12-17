"""Reuse byte-identical frozen A/B scoring code; only target-source/cumulative-ceiling guards adapt."""
import sys,json,hashlib
from pathlib import Path
root=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(root/'src'))
def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main(target,old,locked,lock,out):
    target,old,locked,lock,out=map(Path,(target,old,locked,lock,out))
    manifest=json.loads((target/'checkpoint_manifest.json').read_text())
    assert manifest['source'].endswith('_2026-01.pgn.zst')
    assert 0<manifest['total'] and manifest['total']+280158483<=1000000000
    assert manifest['compressed_sha256']!='1de8eb64fed443f4be310c779e8d60a13bcfc6e3b104bcb39a018eb056edec89'
    path=root/'src/model_b_final.py';source=path.read_text()
    F=json.loads((locked/'model_b_frozen.json').read_text())
    assert sha(path)==F['code']['model_b_final.py']
    old_guard='assert m["source"].endswith("_2026-09.pgn.zst")'
    new_guard='assert m["source"].endswith("_2026-01.pgn.zst")'
    old_cap='assert m["total"]+190542021<=1000000000'
    new_cap='assert m["total"]+280158483<=1000000000'
    assert source.count(old_guard)==source.count(old_cap)==1
    patched=source.replace(old_guard,new_guard).replace(old_cap,new_cap)
    ns={'__file__':str(path),'__name__':'frozen_january_wrapper'}
    exec(compile(patched,str(path),'exec'),ns)
    assert ns['code']()==F['code'] # checks on-disk frozen source and all dependencies
    ns['evaluate']([target,old,locked,lock,out])
    (out/'january_wrapper_receipt.json').write_text(json.dumps(dict(code_sha256=sha(path),guard_before=old_guard,guard_after=new_guard,cap_before=old_cap,cap_after=new_cap,manifest=manifest),indent=2)+'\n')
if __name__=='__main__':main(*sys.argv[1:])
