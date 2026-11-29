"""Independent checks of saved exclusion estimates and bootstrap intervals."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
from compare_exclusions import load_module,FOCAL

b=Path(__file__).resolve().parents[1];out=Path(__file__).resolve().parent/'results';bt=load_module(b)
p=pd.read_csv(b/'quartile_transition_analysis/results/journal_year_panel.csv.gz',dtype={'source_id':str});p=p[p.thai_articles.gt(0)&p.running_var.notna()]
sets=json.loads((out/'selected_sets.json').read_text());fixed=pd.read_csv(out/'fixed_exclusion_estimates.csv').set_index('comparison');draws=pd.read_csv(out/'joint_journal_bootstrap_draws.csv.gz');diff=pd.read_csv(out/'focal_vs_comparison_ci.csv')
for name,ids in sets.items():
    remaining=p[~p.source_id.isin(ids)]
    counts=np.histogram(remaining.running_var,bins=np.arange(101),weights=remaining.thai_articles)[0]
    r=bt.fit_counts(counts,bt.specification());a=fixed.loc[name]
    np.testing.assert_allclose([a.excess_pct,a.observed,a.expected,a.remaining_articles],[r['excess_pct_expected'],r['observed_window'],r['expected_window'],r['n']],atol=1e-8)
    np.testing.assert_allclose(np.nanquantile(draws[name],[.025,.975]),[a.ci_low,a.ci_high],atol=1e-10)
    np.testing.assert_allclose(np.nanquantile(draws['none']-draws[name],[.025,.975]),[a.reduction_ci_low,a.reduction_ci_high],atol=1e-10)
for row in diff.itertuples():np.testing.assert_allclose(np.nanquantile(draws[row.comparison]-draws.focal_five,[.025,.975]),[row.ci_low,row.ci_high],atol=1e-10)
pairs=pd.read_csv(out/'matched_pairs.csv',dtype={'focal_source_id':str,'comparison_source_id':str})
for _,g in pairs.groupby('comparison'):
    assert set(g.focal_source_id)==set(FOCAL) and g.comparison_source_id.nunique()==5
    assert not set(g.comparison_source_id)&set(FOCAL);assert g.thai_volume_ratio.between(.5,2).all()
r=pd.read_csv(out/'comparison_set_estimates.csv');cat=pd.read_csv(out/'journal_catalog.csv',dtype={'source_id':str}).set_index('source_id')
assert len(r)==4000 and r.status.eq('ok').all()
for row in r.itertuples():
    ids=row.set_id.split(';');assert len(set(ids))==5 and not set(ids)&set(FOCAL)
    assert cat.loc[ids,'fit_total'].gt(0).all()
    if row.pool=='mostly_fit':assert cat.loc[ids,'fit_total'].ge(.5*cat.loc[ids,'thai_total']).all()
# Refit a fixed, evenly-spaced subset using row filtering and the frozen routine.
for row in r.iloc[::200].itertuples():
    remaining=p[~p.source_id.isin(row.set_id.split(';'))];counts=np.histogram(remaining.running_var,bins=np.arange(101),weights=remaining.thai_articles)[0]
    np.testing.assert_allclose(bt.fit_counts(counts,bt.specification())['excess_pct_expected'],row.excess_pct,atol=1e-8)
text='Real-data validation passed: all fixed fits independently reproduced by journal-year row filtering and the frozen v2 polynomial routine; all saved fixed-list, reduction and paired-difference intervals reconstructed from draws; all 4,000 comparison sets satisfy uniqueness/nonfocal/fit-range rules; 20 evenly spaced comparison-set fits independently reproduced. Original pooled and focal point estimates reproduced by the main run.\n'
print(text)
with (out.parent/'VALIDATION.txt').open('a') as f:f.write('\n'+text)
