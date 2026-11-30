"""Three-country V1-to-V2 point-estimate bridge (Appendix A8, Tables A7-A9).

Requires original Thai, Singapore and Malaysia publication CSVs, SCImago 2016-2025
and the paper-primary-v4 baseline helper. No input files are modified.
The record-level output must remain local.
"""
from pathlib import Path
import argparse, importlib.util, json, hashlib
import numpy as np
import pandas as pd

p=argparse.ArgumentParser()
p.add_argument('--data-root',type=Path,required=True)
p.add_argument('--rank-dir',type=Path,required=True)
p.add_argument('--module',type=Path,default=Path(__file__).resolve().parents[1]/'bunching_tools.py')
p.add_argument('--reference',type=Path,default=Path(__file__).resolve().parent/'comparison_results/saved_three_country_version_bridge.csv')
p.add_argument('--out',type=Path,required=True)
a=p.parse_args(); a.out.mkdir(parents=True,exist_ok=True)
s=importlib.util.spec_from_file_location('bt',a.module)
bt=importlib.util.module_from_spec(s);s.loader.exec_module(bt)
assert bt.ANALYSIS_VERSION=='paper-primary-v4'

raw=pd.concat([pd.read_csv(a.data_root/f'papers_{c.lower()}.csv',dtype=str).fillna('') for c in bt.COUNTRIES],ignore_index=True)
keys=['affil_country','scopus_paper_id']
raw['year']=raw.year.astype(int)
for c in ['issn','eissn']:raw[c]=raw[c].str.strip()
legacy=bt._legacy_rank_map(a.rank_dir,range(2016,2026))
raw['legacy_pct']=[legacy.get((i,y),legacy.get((e,y),np.nan)) for i,e,y in zip(raw.issn,raw.eissn,raw.year)]
u=raw.drop_duplicates(keys).copy()
papers,_=bt.audit_inputs(a.data_root,a.out/'input_audit')
papers=papers.copy().reset_index(drop=True)
rank_stats=[]
matched={}
for universe in ['all_scored_sources','quartile_labels']:
    print('Loading ranking universe:',universe,flush=True)
    ranks,cats=bt.load_rankings(a.rank_dir,range(2016,2026),rank_universe=universe)
    for y,g in cats.groupby('rank_year'):
        rank_stats.append(dict(universe=universe,year=y,source_category_entries=len(g),sources=g.journal_id.nunique(),categories=g.category_list.nunique()))
    matched[universe]=bt.match_rankings(papers,ranks,audit_out=a.out/universe)
    del ranks,cats
allm=matched['all_scored_sources']; new=matched['quartile_labels']
d=u[keys+['year','journal','legacy_pct']].merge(
    allm[keys+['running_var','journal_id']],on=keys,validate='one_to_one').rename(columns={'running_var':'all_scored_pct','journal_id':'all_scored_journal_id'})
d=d.merge(new[keys+['running_var','journal_id','sjr_best_quartile']],on=keys,validate='one_to_one').rename(columns={'running_var':'quartile_label_pct'})
d['legacy_original_included']=d.year.lt(2025)&d.legacy_pct.notna()
d['revised_included']=d.quartile_label_pct.notna()
assert np.array_equal(d.all_scored_pct.notna(),d.quartile_label_pct.notna()),'Universes differ in matched membership; common-sample bridge required.'
assert d.loc[d.revised_included,'legacy_pct'].notna().all()
assert (d.loc[d.revised_included,'all_scored_journal_id']==d.loc[d.revised_included,'journal_id']).all()
final=d[d.revised_included].copy()
stages=[
 ('01_original',raw[raw.year.lt(2025)],'legacy_pct'),
 ('02_deduplicate',u[u.year.lt(2025)],'legacy_pct'),
 ('03_include_2025',u,'legacy_pct'),
 ('04_restrict_to_final_sample',final,'legacy_pct'),
 ('05_revised_matching_old_universe',final,'all_scored_pct'),
 ('06_revised_ranking_universe',final,'quartile_label_pct'),
 ('07_revised_numerical_fit',final,'quartile_label_pct')]
rows=[]
for stage,frame,col in stages:
  for country in bt.COUNTRIES:
    for period,lo,hi in [('pooled',2016,2025),('pre',2016,2019),('post',2020,2025)]:
        vals=frame.loc[frame.year.between(lo,hi)&frame.affil_country.eq(country),col].dropna()
        if stage.startswith('07'):
            est=bt.point(pd.DataFrame({'running_var':vals}),bt.specification())
            observed=est['observed_window'];expected=est['expected_window']
        else:
            est=bt.legacy_bunching_estimator(vals,n_boot=0)
            window=(est['bins']>=75)&(est['bins']<80)
            observed=est['counts'][window].sum();expected=est['counterfactual'][window].sum()
        row=dict(country=country,stage=stage,period=period,n=len(vals),b=est['b'],percentage_excess=100*est['B']/expected,
                 observed_window=observed,expected_window=expected,B=est['B'])
        rows.append(row)
bridge=pd.DataFrame(rows)
bridge.to_csv(a.out/'coefficient_bridge.csv',index=False)

arch=pd.read_csv(a.reference)
e=bridge[bridge.stage.isin(['01_original','07_revised_numerical_fit'])].copy()
e['archive_stage']=e.stage.map({'01_original':'0_original_code','07_revised_numerical_fit':'5_revised_fit_guards'})
e['archive_period']=e.period.map({'pooled':'2016-2025','pre':'2016-2019','post':'2020-2025'})
chk=e.merge(arch,left_on=['country','archive_period','archive_stage'],right_on=['country','period','stage'],suffixes=('_new','_saved'),validate='one_to_one')
chk['n_match']=chk.n_new==chk.n_saved;chk['b_match']=np.isclose(chk.b_new,chk.b_saved,rtol=0,atol=1e-8)
chk[['country','period_new','stage_new','n_new','n_saved','b_new','b_saved','n_match','b_match']].to_csv(a.out/'endpoint_validation.csv',index=False)
assert len(chk)==18 and chk.n_match.all() and chk.b_match.all(),'Reference endpoint mismatch'
pd.DataFrame(rank_stats).to_csv(a.out/'ranking_universe_counts.csv',index=False)
d.to_csv(a.out/'publication_percentile_comparison.csv.gz',index=False)
print(bridge.to_string(index=False));print('All 18 endpoints reproduced:',chk.n_match.all() and chk.b_match.all(),flush=True)

# Record the exact inputs and archived baseline used in this run.
paths=[a.data_root/f'papers_{c.lower()}.csv' for c in bt.COUNTRIES]+[a.rank_dir/f'scimagojr {y}.csv' for y in range(2016,2026)]+[a.module,a.reference]
(a.out/'input_sha256.json').write_text(json.dumps({f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in paths},indent=2)+'\n')
