"""Prepared, NOT evaluated on chess IDs. Dyadic-cluster variance for a fixed F contrast.
Input: one row per unique selected game, columns
month,control,band,gap_abs,sign,window,y,white_id,black_id,sample_prob
where sign is +/-1, window 0/1, y White-win 0/1, ids keyed hashes.
Reference CSV: baseline Phase E common cells, columns control,band,gap_abs,nov_weight,
with exactly one row per group (filter month=nov first). Use fixed common support;
missing sampled subcells mean no result. Output only aggregate estimates.
"""
import argparse,json
import numpy as np
import pandas as pd

K=["control","band","gap_abs"]

def dyadic_variance(psi,white,black):
    p=pd.DataFrame({"a":white,"b":black,"psi":psi})
    assert (p.a!=p.b).all()
    a=pd.concat([p[["a","psi"]].rename(columns={"a":"id"}),p[["b","psi"]].rename(columns={"b":"id"})])
    player=a.groupby("id").psi.sum().to_numpy()
    a,b=p.a.to_numpy(str),p.b.to_numpy(str)
    p["lo"]=np.where(a<=b,a,b)
    p["hi"]=np.where(a<=b,b,a)
    dyad=p.groupby(["lo","hi"]).psi.sum().to_numpy()
    # Ordered pairs of games sharing either player, with no double counting
    # pairs sharing both. Includes each game's diagonal exactly once.
    return float(player@player-dyad@dyad),float(np.dot(psi,psi)),len(player),len(dyad)

def estimate(d,reference,minimum=25):
    if d[["white_id","black_id"]].isna().any().any():raise ValueError("Missing player identifier")
    if not d.sign.isin([-1,1]).all() or not d.window.isin([0,1]).all() or not d.y.isin([0,1]).all():raise ValueError("Invalid outcome or grouping")
    if not d.sample_prob.between(0,1,inclusive="right").all():raise ValueError("Invalid inclusion probability")
    if reference.duplicated(K).any() or not (reference.nov_weight>0).all():raise ValueError("Invalid fixed support")
    ref=reference[K+["nov_weight"]].copy()
    ref["weight"]=ref.nov_weight/ref.nov_weight.sum()
    d=d.merge(ref,on=K,how="inner",validate="many_to_one")
    d["ipw"]=1/d.sample_prob
    d["wy"]=d.ipw*d.y
    group=K+["window","sign"]
    g=d.groupby(group).agg(n=("y","size"),den=("ipw","sum"),num=("wy","sum")).reset_index()
    if len(g)!=4*len(ref) or g.n.min()<minimum:
        return dict(status="insufficient_sampled_support",groups_found=len(g),groups_required=4*len(ref),minimum=int(g.n.min()) if len(g) else 0)
    g["q"]=g.num/g.den
    z=d.merge(g,on=group,validate="many_to_one")
    z["coef"]=z.weight*z.sign*(2*z.window-1)/(2*z.gap_abs)
    phi=z.coef*z.ipw*(z.y-z.q)/z.den
    m=g.merge(ref,on=K,validate="many_to_one")
    point=float((m.q*m.weight*m.sign*(2*m.window-1)/(2*m.gap_abs)).sum())
    var,iid,nplayers,ndyads=dyadic_variance(phi.to_numpy(),z.white_id.to_numpy(str),z.black_id.to_numpy(str))
    return dict(status="ok" if var>=0 else "negative_dyadic_variance_estimate",
        estimate=point,dyadic_variance=var,iid_reference_variance=iid,
        dyadic_se=float(np.sqrt(var)) if var>=0 else None,
        games=len(z),players=nplayers,dyads=ndyads,minimum_cell=int(g.n.min()))

def test():
    # Synthetic return includes repeated/reversed dyad, shared player, disjoint games.
    a=np.array(["a","b","a","c","d","e"])
    b=np.array(["b","a","c","d","e","f"])
    phi=np.array([.13,-.2,.4,.2,-.1,-.03])
    exact=sum(phi[i]*phi[j] for i in range(len(a)) for j in range(len(a)) if {a[i],b[i]}&{a[j],b[j]})
    actual,_,_,_=dyadic_variance(phi,a,b)
    assert np.isclose(actual,exact)
    # Fixed support with two nested gap cells; direct synthetic reference.
    rng=np.random.default_rng(42);rows=[]
    for g in (.125,.375):
        for w in (0,1):
            for s in (-1,1):
                for i in range(50):
                    rows.append(dict(control="180+0",band=1000,gap_abs=g,window=w,sign=s,y=int(rng.random()<.5+.1*s*w),
                        white_id=f"p{i}",black_id=f"q{(i+w+5)%50}",sample_prob=.5))
    d=pd.DataFrame(rows);ref=pd.DataFrame(dict(control=["180+0"]*2,band=[1000]*2,gap_abs=[.125,.375],nov_weight=[1,2]))
    result=estimate(d,ref);assert result["games"]==400 and result["players"]==100
    assert estimate(d[d.window==0],ref)["status"]=="insufficient_sampled_support"
    print("Synthetic dyadic inclusion-identity and fixed-support tests passed")

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--sample");p.add_argument("--reference");p.add_argument("--out");p.add_argument("--test",action="store_true")
    a=p.parse_args()
    if a.test:test()
    else:
        if not (a.sample and a.reference and a.out):p.error("sample, reference and out required")
        d=pd.read_csv(a.sample,dtype={"white_id":str,"black_id":str});r=pd.read_csv(a.reference)
        ans={str(m):estimate(x,r) for m,x in d.groupby("month")}
        with open(a.out,"w") as f:json.dump(ans,f,indent=2)
