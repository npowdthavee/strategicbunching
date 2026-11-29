"""Reproduce Thailand's V1-to-V2 point-estimate bridge; no bootstrap inference.

Inputs: the original papers_thailand.csv, annual SCImago CSVs (2016-2025),
and the final revised bunching_tools module. No source inputs are modified.
Run: python coefficient_audit.py --data-root audit_inputs --rank-dir audit_inputs/Scimagojr
     --module 'audit_inputs/Scientometrics/bunching_tools(1).py' --out coefficient_audit
"""
from pathlib import Path
import argparse, importlib.util, json, hashlib
import numpy as np
import pandas as pd

p=argparse.ArgumentParser()
p.add_argument('--data-root',type=Path,required=True)
p.add_argument('--rank-dir',type=Path,required=True)
p.add_argument('--module',type=Path,required=True)
p.add_argument('--out',type=Path,required=True)
a=p.parse_args(); a.out.mkdir(parents=True,exist_ok=True)
s=importlib.util.spec_from_file_location('bt',a.module)
bt=importlib.util.module_from_spec(s);s.loader.exec_module(bt)

raw=pd.read_csv(a.data_root/'papers_thailand.csv',dtype=str).fillna('')
raw['year']=raw.year.astype(int)
for c in ['issn','eissn']:raw[c]=raw[c].str.strip()
legacy=bt._legacy_rank_map(a.rank_dir,range(2016,2026))
raw['legacy_pct']=[legacy.get((i,y),legacy.get((e,y),np.nan)) for i,e,y in zip(raw.issn,raw.eissn,raw.year)]
u=raw.drop_duplicates('scopus_paper_id').copy()
papers,_=bt.audit_inputs(a.data_root,a.out/'input_audit')
papers=papers[papers.affil_country.eq('Thailand')].copy().reset_index(drop=True)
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
d=u[['scopus_paper_id','year','journal','legacy_pct']].merge(
    allm[['scopus_paper_id','running_var','journal_id']],on='scopus_paper_id',validate='one_to_one').rename(columns={'running_var':'all_scored_pct','journal_id':'all_scored_journal_id'})
d=d.merge(new[['scopus_paper_id','running_var','journal_id','sjr_best_quartile']],on='scopus_paper_id',validate='one_to_one').rename(columns={'running_var':'quartile_label_pct'})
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
    for period,lo,hi in [('pooled',2016,2025),('pre',2016,2019),('post',2020,2025)]:
        vals=frame.loc[frame.year.between(lo,hi),col].dropna()
        if stage.startswith('07'):
            est=bt.point(pd.DataFrame({'running_var':vals}),bt.specification())
            observed=est['observed_window'];expected=est['expected_window']
        else:
            est=bt.legacy_bunching_estimator(vals,n_boot=0)
            window=(est['bins']>=75)&(est['bins']<80)
            observed=est['counts'][window].sum();expected=est['counterfactual'][window].sum()
        row=dict(stage=stage,period=period,n=len(vals),b=est['b'],percentage_excess=100*est['B']/expected,
                 observed_window=observed,expected_window=expected,B=est['B'])
        rows.append(row)
bridge=pd.DataFrame(rows)
bridge.to_csv(a.out/'coefficient_bridge.csv',index=False)
assert np.isclose(bridge.query("stage=='01_original' and period=='pooled'").iloc[0].b,.6261982239089003,atol=1e-8)
assert int(bridge.query("stage=='01_original' and period=='pooled'").iloc[0].n)==149402
assert int(bridge.query("stage=='07_revised_numerical_fit' and period=='pooled'").iloc[0].n)==174790
pd.DataFrame(rank_stats).to_csv(a.out/'ranking_universe_counts.csv',index=False)
d.to_csv(a.out/'publication_percentile_comparison.csv',index=False)

def in_window(v):return (v>=75)&(v<80)
movement=[]
for period,lo,hi in [('pooled',2016,2025),('pre',2016,2019),('post',2020,2025)]:
    g=final[final.year.between(lo,hi)]
    x,y=g.all_scored_pct,g.quartile_label_pct
    movement.append(dict(period=period,n=len(g),changed=int((~np.isclose(x,y,atol=1e-10,rtol=0)).sum()),
        moved_down=int((y<x-1e-10).sum()),moved_up=int((y>x+1e-10).sum()),
        crossed_75_down=int(((x>=75)&(y<75)).sum()),crossed_75_up=int(((x<75)&(y>=75)).sum()),
        entered_75_80=int((~in_window(x)&in_window(y)).sum()),left_75_80=int((in_window(x)&~in_window(y)).sum()),
        old_window_count=int(in_window(x).sum()),new_window_count=int(in_window(y).sum()),
        max_abs_change=float((x-y).abs().max()),median_change=float((y-x).median())))
pd.DataFrame(movement).to_csv(a.out/'percentile_movement.csv',index=False)

changes=final[~np.isclose(final.legacy_pct,final.all_scored_pct,atol=1e-10,rtol=0)].copy()
changes.to_csv(a.out/'matching_only_percentile_changes.csv',index=False)
j=final.groupby(['year','journal_id','journal']).agg(n=('scopus_paper_id','size'),old_pct=('all_scored_pct','first'),new_pct=('quartile_label_pct','first'),official_quartile=('sjr_best_quartile','first')).reset_index()
j['old_in_window']=in_window(j.old_pct);j['new_in_window']=in_window(j.new_pct)
j['window_count_change']=j.n*(j.new_in_window.astype(int)-j.old_in_window.astype(int))
j=j.sort_values('window_count_change',ascending=False)
j.to_csv(a.out/'journal_year_percentile_changes.csv',index=False)
hashes={str(f):hashlib.sha256(f.read_bytes()).hexdigest() for f in [a.module,a.data_root/'papers_thailand.csv',*sorted(a.rank_dir.glob('*.csv'))]}
(a.out/'input_sha256.json').write_text(json.dumps(hashes,indent=2))
print(bridge.to_string(index=False))
print('MOVEMENTS',pd.DataFrame(movement).to_string(index=False))
print('MATCHING-ONLY CHANGES',len(changes));print(changes.to_string(index=False))
print('PRE WINDOW MOVEMENTS');print(j[j.year.le(2019)&j.window_count_change.ne(0)].head(20).to_string(index=False))
