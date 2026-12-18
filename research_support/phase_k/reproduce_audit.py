"""Boundary count reconciliation and January gate arithmetic audit (no refit)."""
import argparse,hashlib,json
from pathlib import Path
import numpy as np,pandas as pd

def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def audit(nov,legacy,counts,jan,out):
    out.mkdir(parents=True,exist_ok=True)
    expected={'extended':'b30548367b9d3d663d811fab41374769b7bde2051ebb61d756d6b6fd93fe8bd6',
       'legacy':'f6540a0b41e754e3e92b24595af6313737252bbda3b9dd88be4ace4abe436a72',
       'legacy_counts':'aebbaa56ecd11965f313c622975f37df3b0835121f0eff5499f6a59747dcb80e'}
    assert {k:sha(p) for k,p in [('extended',nov),('legacy',legacy),('legacy_counts',counts)]}==expected
    a=pd.read_csv(nov);b=pd.read_csv(legacy);co=pd.read_csv(counts).set_index('stage')['count']
    x=a[(a.control=='180+0')&a.cause.isin(['checkmate','normal_decisive_nonmate'])&a.result.isin(['1-0','0-1'])&a.gap.between(-400,399)]
    y=b[(b.termination=='board')&b.result.isin(['1-0','0-1'])]
    key=['rating','gap','equal','result','plies']
    x=x.groupby(key)[['count','gap_sum']].sum();y=y.groupby(key)[['count','gap_sum']].sum()
    d=x.subtract(y,fill_value=0).astype('int64');z=d[(d['count']!=0)|(d.gap_sum!=0)].reset_index()
    assert x['count'].sum()==10661862 and y['count'].sum()==co['gap_lt_400']==10661834
    assert z['count'].sum()==28 and (z['count']>0).all() and (z.gap==-400).all() and (z.gap_sum==-400*z['count']).all()
    z.to_csv(out/'nov_boundary_cells.csv',index=False)
    G=json.loads((jan/'ab/comparison_gate.json').read_text());S=pd.read_csv(jan/'ab/comparison_scores.csv').set_index('model')
    I=pd.read_csv(jan/'ab/comparison_intervals.csv')
    A=G['original_A_gate']
    def interval(m):
        q=I[I.model==m];a=q.weight.to_numpy();e=q.predicted-q.observed
        return np.average(abs(e),weights=a),np.average(np.sign(q.predicted)==np.sign(q.observed),weights=a)
    for model in S.index:assert np.allclose(interval(model),S.loc[model,['interval_mae','interval_sign']].to_numpy(float),atol=1e-12)
    B=S.loc['B'];AR=S.loc['A_refit']
    metrics={'mark_gain':float(AR.mark-B.mark),'joint_gain':float(AR.joint-B.joint),
             'mae_gain':float(AR.interval_mae-B.interval_mae),'sign':float(B.interval_sign)}
    for k,v in metrics.items():assert abs(v-G['metrics'][k])<1e-12
    btests={'mark_gain':metrics['mark_gain']>=.0002,'joint_gain':metrics['joint_gain']>=.005,
            'mae_gain':metrics['mae_gain']>=.005,'sign':metrics['sign']>=.65}
    atests={'mark_gain_vs_constant':A['gain_vs_constant']>=.00005,'mark_gain_vs_single':A['gain_vs_single']>=.000025,
            'near_flexible':A['excess_vs_flexible']<=.00002,'interval_mae':A['interval_mae']<=.08,
            'interval_sign':A['interval_sign']>=.65,'interval_gain_vs_single':A['single_interval_mae']-A['interval_mae']>=.005}
    assert btests==G['tests'] and atests==A['tests']
    coverage=bool(B.coverage>=.95 and B.interval_cells/455>=.80 and B.reference_weight_coverage>=.90)
    assert coverage and A['coverage']>=.95 and A['interval_cell_coverage']>=.80 and A['interval_reference_weight_coverage']>=.90
    q=I[(I.model=='A')&(I.control=='180+0')&I.band.isin([2000,2200])&(I.cause=='checkmate')]
    directions={}
    for t1,t2 in [(13,28),(28,48)]:
        h=q[(q.t1==t1)&(q.t2==t2)];assert len(h)==2
        key=f'{t1}_{t2}';directions[key]={'observed_mean':float(h.observed.mean()),'predicted_mean':float(h.predicted.mean())}
        for name,val in directions[key].items():assert abs(val-A['directional_secondary'][key][name])<1e-12
    M=pd.read_csv(jan/'phase_i/metrics.csv');M=M[(M.dataset=='pair_nov25')&(M.control=='ALL')].set_index('model')
    N=pd.read_csv(jan/'phase_i/nll.csv');N=N[N.dataset=='curve_nov25'].set_index('model')
    itests={'pair_composition_mae_beats_zero':bool(M.loc['frozen_mix','weighted_mae']<M.loc['zero_time','weighted_mae']),
            'curve_frozen_shrink50_pooled_nll_beats_frozen_mix':bool(N.loc['frozen_shrink50','nll']<N.loc['frozen_mix','nll']),
            'curve_category_shrink50_nll_beats_category_const':bool(N.loc['category_shrink50','nll']<N.loc['category_const','nll'])}
    assert itests==json.loads((jan/'phase_i/receipt.json').read_text())['comparisons']
    result=dict(input_sha256=expected,strict_count=int(y['count'].sum()),half_open_count=int(x['count'].sum()),additional_games=int(z['count'].sum()),
        additional_cells=len(z),exact_signed_gap=-400,additional_white_wins=int(z.loc[z.result=='1-0','count'].sum()),
        note='Internal count discrepancy reproduced exactly; predecessor filter convention not independently verified.',
        jan_a_primary=atests,jan_b_primary=btests,jan_coverage=coverage,jan_a_secondary_hazard_within_tolerance=A['hazard_joint_excess_vs_empirical']<=.015,
        jan_a_secondary_direction=directions,jan_phase_i=itests,jan_b_metrics=metrics,
        four_month_raw=95146393+95395628+89616462+94604722,
        four_month_model_cohort=70508477+70658736+66808865+int(B.n),
        four_month_decisive_mark=67835941+67990217+64295130+int(B.decisive))
    (out/'audit_receipt.json').write_text(json.dumps(result,indent=2)+'\n')
if __name__=='__main__':
    a=argparse.ArgumentParser()
    for k in ['nov','legacy','counts','jan','out']:a.add_argument('--'+k,type=Path,required=True)
    x=a.parse_args();audit(x.nov,x.legacy,x.counts,x.jan,x.out)
