"""Descriptive summary of the archived, exact September Phase J aggregate tables.
Usage: python summarize_september.py /path/to/results/phase_j summary.json
The published source tables contain no player identifiers.
"""
import argparse
import json
from pathlib import Path
import numpy as np
import pandas as pd

def summarize(path):
    receipt = json.loads((path/'receipt.json').read_text())
    assert receipt['matched_to_exact_histogram'] is True
    assert receipt['histogram_sha256'] == '3a4cc3410f67d19f6e3ec7f8ec0cbd5821535a014d41a0a2cc56244d9de37bf2'
    assert receipt['predictions_content_sha256'] == '33722c20fbc346033b2c7cf50ea4d746958e558694931bff6b14e0a365e40a02'
    r = pd.read_csv(path/'group_results.csv')
    a = pd.read_csv(path/'activity.csv')
    c = pd.read_csv(path/'composition.csv')
    s = pd.read_csv(path/'sensitivity_summary.csv').set_index('analysis')
    keys = ['control','band']
    baseline = r[r.analysis=='all_games'].copy()
    assert len(baseline)==len(a)==len(c)==receipt['groups']==49
    assert not r.duplicated(keys+['analysis']).any()
    assert not a.duplicated(keys).any() and not c.duplicated(keys).any()
    assert baseline.games.sum()==a.games.sum()==receipt['selected']
    assert set(r.status)=={'ok'} and r.min_cell.min()>=25
    def avg(q,k,w='nov_weight'):
        return float(np.average(q[k],weights=q[w]))
    activity = {}
    for name in ['repeat_incidence','exclude_top_1pct_incidence_share','exclude_top_1pct_game_share',
                 'exclude_top_5pct_incidence_share','exclude_top_5pct_game_share']:
        activity[name] = {'game_weighted_mean':avg(a,name,'games'),'min':float(a[name].min()),'max':float(a[name].max())}
    comp = {'within_pair_tv':avg(c,'within_pair_tv'),'same_window_tv_vs_nov':avg(c,'same_window_tv_vs_nov'),
            'groups_with_within_pair_tv_above_same_window':int((c.within_pair_tv>c.same_window_tv_vs_nov).sum())}
    comp['descriptive_ratio']=comp['within_pair_tv']/comp['same_window_tv_vs_nov']
    vd = baseline.variance_ratio
    var = {'median_dyadic_to_iid_variance':float(vd.median()),'min':float(vd.min()),'max':float(vd.max()),
           'groups_ratio_gt_one':int((vd>1).sum()),'median_dyadic_to_iid_se':float(np.sqrt(vd).median()),
           'unadjusted_dyadic_intervals_below_zero':int((baseline.normal_95_high<0).sum()),
           'unadjusted_dyadic_intervals_above_zero':int((baseline.normal_95_low>0).sum()),
           'unadjusted_dyadic_intervals_containing_zero':int(((baseline.normal_95_low<=0)&(baseline.normal_95_high>=0)).sum())}
    results={}
    for name,q in r.groupby('analysis'):
        assert len(q)==49 and float(s.loc[name,'coverage'])==1
        results[name]={'supported_groups':len(q),'games':int(q.games.sum()),'min_cell':int(q.min_cell.min()),
                       'weighted_tv':avg(q,'within_pair_tv'),'weighted_signed_contrast':avg(q,'estimate'),
                       'weighted_abs_contrast':float(np.average(abs(q.estimate),weights=q.nov_weight)),
                       'weighted_contrast_mae_vs_all':float(s.loc[name,'weighted_mae_vs_all']),
                       'weighted_contrast_sign_agreement_vs_all':float(s.loc[name,'weighted_sign_agreement']),
                       'weighted_tv_mae_vs_all':float(s.loc[name,'weighted_tv_mae_vs_all'])}
    return {'description':'Descriptive group summaries; no pooled independent-game or multiplicity-adjusted inference.',
            'source_run':49983658544,'receipt':receipt,'activity':activity,'composition':comp,'variance':var,'sensitivity':results}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('output',type=Path)
    a=p.parse_args();a.output.write_text(json.dumps(summarize(a.source),indent=2)+'\n')
