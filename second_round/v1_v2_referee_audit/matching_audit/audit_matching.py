from pathlib import Path
import importlib.util,json
import pandas as pd,numpy as np
import argparse
parser=argparse.ArgumentParser()
parser.add_argument('--data-root', type=Path, required=True, help='Directory with papers_thailand.csv and Scimagojr/scimagojr YEAR.csv')
parser.add_argument('--out', type=Path, default=Path('audit_rerun'))
args=parser.parse_args()
base=args.data_root
spec=importlib.util.spec_from_file_location('bt',Path(__file__).parent/'bunching_tools_v2.py');bt=importlib.util.module_from_spec(spec);spec.loader.exec_module(bt)
out=args.out;out.mkdir(parents=True,exist_ok=True)
raw=pd.read_csv(base/'papers_thailand.csv',dtype=str).fillna('');raw['year']=raw.year.astype(int)
for c in ['issn','eissn']:raw[c]=raw[c].str.strip()
legacy=bt._legacy_rank_map(base/'Scimagojr',range(2016,2026))
def oldmatch(d):return pd.Series([legacy.get((a,y),legacy.get((b,y),np.nan)) for a,b,y in zip(d.issn,d.eissn,d.year)],index=d.index)
raw['legacy_pct']=oldmatch(raw);raw['old_matched']=raw.legacy_pct.notna() & raw.year.lt(2025)
u=raw.drop_duplicates('scopus_paper_id').copy().reset_index(drop=True)
papers,audit=bt.audit_inputs(base,out)
ranks,cats=bt.load_rankings(base/'Scimagojr',range(2016,2026))
new=bt.match_rankings(papers,ranks,audit_out=out)
a=u.merge(new[['scopus_paper_id','running_var','journal_id','sjr_best_quartile']],on='scopus_paper_id',validate='one_to_one')
a['new_matched']=a.running_var.notna();a['legacy_all_years']=a.legacy_pct.notna()
a.to_csv(out/'record_comparison.csv',index=False)
summary={'raw':len(raw),'unique':len(u),'original_matched_rows':int(raw.old_matched.sum()),'original_matched_unique':int(u.old_matched.sum()),'legacy_all_years_unique':int(u.legacy_pct.notna().sum()),'new_matched_unique':int(a.new_matched.sum()),'new_2025':int(a.loc[a.year.eq(2025),'new_matched'].sum()),'lost_vs_all_years':int((a.legacy_all_years&~a.new_matched).sum()),'gained_vs_all_years':int((~a.legacy_all_years&a.new_matched).sum())}
print(json.dumps(summary,indent=2));(out/'summary.json').write_text(json.dumps(summary,indent=2))
print('LOST',a.loc[a.legacy_all_years&~a.new_matched].groupby(['year','journal','issn','eissn']).size().to_string())
print('GAINED',a.loc[~a.legacy_all_years&a.new_matched].groupby(['year','journal','issn','eissn']).size().to_string())
y=a.groupby('year').agg(unique=('scopus_paper_id','size'),original=('old_matched','sum'),legacy_all_years=('legacy_all_years','sum'),revised=('new_matched','sum'));y.to_csv(out/'matching_by_year.csv');print(y.to_string())
for period,lo,hi in [('pre',2016,2019),('post',2020,2025),('pooled',2016,2025)]:
 for label,df,col in [('original',raw[raw.old_matched], 'legacy_pct'),('deduplicated',u[u.old_matched],'legacy_pct'),('all_years',a,'legacy_pct'),('revised',a,'running_var')]:
  d=df[df.year.between(lo,hi)][col].dropna();r=bt.legacy_bunching_estimator(d,n_boot=0);print('ESTIMATE',label,period,len(d),r['b'])
