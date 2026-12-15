import csv,sys
from pathlib import Path
p=Path(sys.argv[1])
with (p/"counts.csv").open() as f:
    counts={r["stage"]:int(r["count"]) for r in csv.DictReader(f)}
expected=dict(all=4,no_bots=3,no_tournaments=2,normal_or_time=2,board=1,decisive=1,gap_lt_400=1)
expected["180+0"]=2
for k,v in expected.items():assert counts[k]==v,(k,counts[k],v)
with (p/"hist.csv").open() as f: rows=list(csv.DictReader(f))
assert len(rows)==2
assert any(r["plies"]=="7" and r["gap"]=="-25" and r["result"]=="1-0" for r in rows)
assert any(r["plies"]=="2" and r["termination"]=="clock" for r in rows)
print("Synthetic selection and histogram tests passed")
