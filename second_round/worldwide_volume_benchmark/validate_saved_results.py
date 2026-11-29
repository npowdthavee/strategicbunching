from pathlib import Path
import numpy as np,pandas as pd
b=Path(__file__).resolve().parent;r=b/'results'
p=pd.read_csv(r/'window_comparisons.csv');c=pd.read_csv(r/'window_comparisons_ci.csv');keys=['benchmark','period','lower','upper_exclusive'];m=p.merge(c,on=keys,suffixes=('_old','_ci'),validate='one_to_one')
for metric in ['observed','expected','difference','percent_difference']:
 np.testing.assert_allclose(m[metric+'_old'],m[metric+'_ci'],rtol=1e-10,atol=1e-9)
d=pd.read_csv(r/'journal_bootstrap_draws.csv.gz');delta=pd.read_csv(r/'period_differences_ci.csv')
assert len(d)==2000*60
for _,row in c.iterrows():
 z=d[(d.benchmark==row.benchmark)&(d.period==row.period)&(d.lower==row.lower)&(d.upper_exclusive==row.upper_exclusive)]
 assert len(z)==2000 and z.replication.nunique()==2000
 vals=100*(z.observed/z.expected-1);np.testing.assert_allclose(z.percent_difference,vals,atol=1e-10)
 low,high=np.quantile(vals,[.025,.975]);np.testing.assert_allclose([low,high],[row.percent_difference_ci_low,row.percent_difference_ci_high],atol=1e-10)
for _,row in delta.iterrows():
 z=d[(d.benchmark==row.benchmark)&(d.lower==row.lower)&(d.upper_exclusive==row.upper_exclusive)]
 wide=z.pivot(index='replication',columns='period',values='percent_difference');v=wide['2020-2025']-wide['2016-2019'];np.testing.assert_allclose(np.quantile(v,[.025,.975]),[row.ci_low,row.ci_high],atol=1e-10)
assert c.percent_difference_valid_reps.min()==2000 and delta.valid_reps.min()==2000
panel=pd.read_csv(r/'journal_year_expected_counts.csv.gz');excluded=pd.read_csv(r/'excluded_journal_years.csv.gz')
assert panel.thai_articles.sum()+excluded.thai_articles.sum()==174790
for name in ['year','year_area']:
 totals=panel.groupby('year')[['thai_articles','expected_'+name]].sum();np.testing.assert_allclose(totals.iloc[:,0],totals.iloc[:,1])
with (b/'VALIDATION.txt').open('a') as f:f.write('\nReal-data validation: all 60 bootstrap point estimates agree with the original implementation; all 60 percentage intervals independently reproduced from 120,000 saved draw rows; all 20 direct period-difference intervals independently reproduced from paired draws; all 2,000 draws valid for every reported interval. Annual calibration totals and sample reconciliation passed.\n')
print('All real-data validations passed; point estimates unchanged; all intervals have 2000 valid draws.')
