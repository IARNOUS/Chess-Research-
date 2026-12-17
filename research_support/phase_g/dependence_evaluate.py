"""Aggregate-only dependence audit for a chronological prefix or a verified full stream.
No raw IDs leave the run; input rows are run-local integer player keys.
"""
import argparse, json, sys
from pathlib import Path
import numpy as np
import pandas as pd
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"phase_f"))
from dyadic_uncertainty import estimate

def main(sample,reference,output,scope):
    d=pd.read_csv(sample,dtype={"white_id":str,"black_id":str})
    r=pd.read_csv(reference)
    r=r[(r.spec=="baseline")&(r.month=="nov")&(r.control=="180+0")&r.band.isin([1000,2200])]
    records=[]
    for month in sorted(d.month.unique()):
        for band in (1000,2200):
            q=d[(d.month==month)&(d.band==band)]
            ref=r[r.band==band]
            assert not ref.empty and not ref.duplicated(["control","band","gap_abs"]).any()
            for minimum in (25,10):
                ans=estimate(q,ref,minimum)
                ans.update(month=month,band=band,minimum_required=minimum,scope=scope,
                    eligible_sample_rows=len(q),reference_cells=len(ref))
                if ans["status"]=="ok":
                    se=ans["dyadic_se"];iid=np.sqrt(ans["iid_reference_variance"])
                    ans.update(iid_se=float(iid),variance_ratio=ans["dyadic_variance"]/ans["iid_reference_variance"] if iid>0 else None,
                        dyadic_normal_interval=[ans["estimate"]-1.96*se,ans["estimate"]+1.96*se])
                records.append(ans)
            # Report game-count concentration, with no individual identifiers.
            deg=pd.concat([q.white_id,q.black_id]).value_counts()
            if len(deg):
                records.append(dict(month=month,band=band,scope=scope,status="degree_summary",games=len(q),
                    players=len(deg),share_top_1pct_incidence=float(deg.iloc[:max(1,int(np.ceil(len(deg)*.01)))].sum()/deg.sum()),
                    max_player_games=int(deg.max()),repeat_player_incidence=float(deg[deg>1].sum()/deg.sum())))
    if not records:raise ValueError("No supported sample rows")
    Path(output).write_text(json.dumps(records,indent=2)+"\n")

if __name__=="__main__":
    a=argparse.ArgumentParser();a.add_argument("sample");a.add_argument("reference");a.add_argument("output");a.add_argument("--scope",choices=["prefix_pilot","full_archive_hash_sample"],required=True);v=a.parse_args();main(v.sample,v.reference,v.output,v.scope)
