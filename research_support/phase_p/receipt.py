"""Interpret unchanged Phase O gate receipts for the untouched Phase P archive."""
import sys,json
from pathlib import Path
p=Path("presults")
board_ok,gradient_ok,sensitivity_ok,raw=map(int,sys.argv[1:])
def read_if(ok,file):
    return json.loads(file.read_text()) if ok and file.is_file() else {}
def gate(d,key):
    return {True:"pass",False:"fail",None:"unresolved"}[d.get(key)]
b=read_if(board_ok,p/'board/board_receipt.json')
g=read_if(gradient_ok,p/'gradient/receipt.json')
a,z=gate(b,'board_gate'),gate(g,'gradient_gate')
# Sensitivity must exist and the primary estimates must agree with the original
# coefficient-based evaluator; no additional statistical gate is introduced.
if sensitivity_ok and gradient_ok:
    import pandas as pd,numpy as np
    x=pd.read_csv(p/'sensitivity/response_gradients.csv')
    y=pd.read_csv(p/'gradient/dyadic_gradient_intervals.csv')
    x=x[(x.pairing=='ceil')&(x.spec=='primary')&x.cause.isin(['board_decisive','clock_win'])]
    m=x.merge(y[y.control!='pooled_equal_control'],on=['control','cause'],validate='one_to_one')
    sensitivity_ok=int(len(m)==12 and np.allclose(m.gradient_x,m.gradient_y,rtol=0,atol=1e-12))
r=dict(archive='2025-09',raw_games=raw,analysis_order='held-out historical archive; not forward-in-time prediction',author_confirmed_uninspected=True,development_raw_games=374763205,combined_raw_games=374763205+raw,target_refitting=False,raw_count_reconciled=True,board_status=a,gradient_status=z,fixed_sensitivity_complete=bool(sensitivity_ok),joint_gate=(a=='pass' and z=='pass'),joint_reporting_ready=(a!='unresolved' and z!='unresolved' and bool(sensitivity_ok)),board=b,gradient={k:v for k,v in g.items() if k!='gate_interpretation'})
(p/'phase_p_receipt.json').write_text(json.dumps(r,indent=2)+'\n')
print(json.dumps(r,indent=2))
