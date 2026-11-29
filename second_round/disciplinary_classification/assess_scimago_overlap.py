"""Independent feasibility audit of SCImago broad-area alternatives for H4.
Uses unmodified v2 matching/ranking code from handover. No network calls.
"""
from pathlib import Path
import sys,json,collections
import pandas as pd
import numpy as np

ROOT=Path(__file__).resolve().parent
DAT=ROOT/'input'/'raw_data'
CODE=ROOT/'input'/'baseline_v2_code'
OUT=ROOT/'results'
OUT.mkdir(exist_ok=True)
sys.path.insert(0,str(CODE))
from bunching_tools import prepare

A={'Social Sciences','Economics, Econometrics and Finance','Business, Management and Accounting','Psychology'}
B={'Medicine','Physics and Astronomy','Engineering','Chemistry'}
C_A={'SOCI','ECON','BUSI','PSYC'}
C_B={'MEDI','PHYS','ENGI','CHEM'}

def parse_areas(x):
    if pd.isna(x):return set()
    return {v.strip() for v in str(x).split(';') if v.strip()}
def assign(x):
    a=bool(x&A);b=bool(x&B)
    return 'both' if a and b else ('group_A_only' if a else ('group_B_only' if b else 'neither'))

def query_group(code):
    return 'group_A_query' if code in C_A else ('group_B_query' if code in C_B else 'other_query')

print('loading matching and ranks v2 ...',flush=True)
d,ranks,categories,papers=prepare(DAT,OUT/'v2_matching',list(range(2016,2026)),['Thailand'],require_lag=False,rank_universe='quartile_labels')
valid=d[d.running_var.notna()].copy()
print('v2 match N',len(valid),'unique',valid.scopus_paper_id.nunique(),'ranks',len(ranks),'categories',len(categories),flush=True)
if len(valid)!=174790:raise AssertionError(f'Expected 174790, got {len(valid)}')
valid['areas_set']=valid['areas'].map(parse_areas)
valid['scimago_area_group']=valid.areas_set.map(assign)
valid['original_query_group']=valid.subject_code.map(query_group)
valid['n_areas']=valid.areas_set.map(len)
valid['near_fit_range']=valid.running_var.ge(60)&valid.running_var.lt(90)
valid['in_measure_window']=valid.running_var.ge(75)&valid.running_var.lt(80)
valid['in_excluded_window']=valid.running_var.ge(70)&valid.running_var.lt(80)

all_areas=collections.Counter(t for s in valid.areas_set for t in s)
unique_area_labels=sorted(all_areas)
unknown_labels=sorted(set(unique_area_labels)-(A|B))
print('unique labels',len(unique_area_labels),'unmapped sample labels:',unknown_labels,flush=True)

cross=pd.crosstab(valid.original_query_group, valid.scimago_area_group,margins=True)
cross.to_csv(OUT/'h4_query_vs_scimago_area_crosstab.csv')
print('CROSSTAB ALL:',flush=True);print(cross.to_string(),flush=True)

result=[]
for label, g in [('all_v2_matched',valid),('original_h4_query_sample',valid[valid.original_query_group.ne('other_query')]),('fit_60_90',valid[valid.near_fit_range]),('boundary_75_80',valid[valid.in_measure_window]),('original_h4_query_boundary_75_80',valid[valid.in_measure_window & valid.original_query_group.ne('other_query')])]:
    counts=g.scimago_area_group.value_counts()
    result.append(dict(sample=label,N=len(g),unique_journal_years=g[['year','journal_id']].drop_duplicates().shape[0],
       group_A_only=int(counts.get('group_A_only',0)),group_B_only=int(counts.get('group_B_only',0)),
       both=int(counts.get('both',0)),neither=int(counts.get('neither',0)),
       both_pct=100*counts.get('both',0)/len(g) if len(g) else np.nan,
       h4_exclusive_coverage_pct=100*(counts.get('group_A_only',0)+counts.get('group_B_only',0))/len(g) if len(g) else np.nan))
summary=pd.DataFrame(result)
summary.to_csv(OUT/'overlap_summary.csv',index=False)
print('SAMPLE SUMMARY',flush=True);print(summary.to_string(index=False),flush=True)

sj=valid[['year','journal_id','areas','n_areas','running_var','scimago_area_group','in_measure_window']].drop_duplicates(['year','journal_id'])
counts=sj.scimago_area_group.value_counts()
jsummary=dict(N=len(sj),**{k:int(counts.get(k,0)) for k in ['group_A_only','group_B_only','both','neither']})
with open(OUT/'journal_year_summary.json','w') as f:json.dump(jsummary,f,indent=2)
print('JOURNAL YEAR',jsummary,flush=True)

cross_near=pd.crosstab(valid.loc[valid.in_measure_window,'original_query_group'],valid.loc[valid.in_measure_window,'scimago_area_group'],margins=True)
cross_near.to_csv(OUT/'h4_query_vs_scimago_area_crosstab_75_80.csv')
print('CROSSTAB 75-80:',flush=True);print(cross_near.to_string(),flush=True)

# Instances where query H4 group and SCImago exclusive H4 group assign a different group.
comparison=valid[valid.original_query_group.ne('other_query')].copy()
comparison['opposite_exclusive']=(comparison.original_query_group.eq('group_A_query') & comparison.scimago_area_group.eq('group_B_only')) | (comparison.original_query_group.eq('group_B_query') & comparison.scimago_area_group.eq('group_A_only'))
compare_dict={'original_h4_query_records':len(comparison),'opposite_exclusive_n':int(comparison.opposite_exclusive.sum()),'both_n':int(comparison.scimago_area_group.eq('both').sum()),'neither_n':int(comparison.scimago_area_group.eq('neither').sum()),'original_A_n':int(comparison.original_query_group.eq('group_A_query').sum()),'original_B_n':int(comparison.original_query_group.eq('group_B_query').sum())}
with open(OUT/'h4_disagreement_summary.json','w') as f:json.dump(compare_dict,f,indent=2)
print('H4 DISAGREEMENT:',compare_dict,flush=True)

# Frequent overlapping journals by Thai paper count, for diagnostic purposes only.
overlap_journals=valid.loc[valid.scimago_area_group.eq('both')].groupby(['journal_id','title'],dropna=False).agg(thai_papers=('scopus_paper_id','size'),journal_years=('year','nunique'),n_in_75_80=('in_measure_window','sum')).sort_values('thai_papers',ascending=False).head(30)
overlap_journals.to_csv(OUT/'top_ambiguous_journals.csv')

# More informative barometer of classification: the number of papers in the new exclusive groups vs original H4
# and what proportion are shared across current query groupings.
for k,g in valid.groupby('year'):
    pass
peryear=pd.crosstab(valid.year,valid.scimago_area_group)
peryear.to_csv(OUT/'year_by_area_group.csv')

# Raw duplicate subject check, independently confirm query order issue.
raw=pd.read_csv(DAT/'papers_thailand.csv',dtype=str).fillna('')
code_n=raw.groupby('scopus_paper_id').subject_code.nunique()
raw_audit={'raw_rows':len(raw),'unique_papers':raw.scopus_paper_id.nunique(),'ids_with_multiple_rows':int((raw.groupby('scopus_paper_id').size()>1).sum()),'ids_with_multiple_distinct_subject_codes':int((code_n>1).sum())}
with open(OUT/'raw_subject_duplication_summary.json','w') as f:json.dump(raw_audit,f,indent=2)
print('RAW DUPLICATES:',raw_audit,flush=True)

print('SAVED',str(OUT),flush=True)

# Granular SCImago categories and approximate mapping to broad areas, avoiding
# assumptions about which category in a multi-area source belongs to which area.
cat_by_jy=categories.merge(ranks[['rank_year','journal_id','areas']], on=['rank_year','journal_id'],how='inner',validate='many_to_one')
cat_by_jy['area_set']=cat_by_jy.areas.map(parse_areas)
cat_by_jy['n_areas']=cat_by_jy.area_set.map(len)
source_cat_counts=cat_by_jy.groupby(['rank_year','journal_id']).category_list.nunique()
source_cat_multi=(source_cat_counts>1)
matched_source_cat_counts=source_cat_counts.reindex(pd.MultiIndex.from_frame(sj[['year','journal_id']].rename(columns={'year':'rank_year'}))).dropna()
valid['source_n_categories']=[int(source_cat_counts.get((yr,j),0)) for yr,j in zip(valid.year,valid.journal_id)]
category_metrics={
    'eligible_matched_journal_years':len(sj),
    'journal_years_multiple_granular_categories':int(matched_source_cat_counts.gt(1).sum()),
    'journal_years_multiple_granular_categories_pct':round(100*matched_source_cat_counts.gt(1).mean(),3),
    'paper_records_multiple_granular_categories':int(valid.source_n_categories.gt(1).sum()),
    'paper_records_multiple_granular_categories_pct':round(100*valid.source_n_categories.gt(1).mean(),3),
    'papers_in_sources_multiple_broad_areas':int(valid.n_areas.gt(1).sum()),
    'papers_in_sources_multiple_broad_areas_pct':round(100*valid.n_areas.gt(1).mean(),3),
    'unique_journals':int(sj.journal_id.nunique()),
    'journals_ever_both_H4_groups':int(sj.loc[sj.scimago_area_group.eq('both'),'journal_id'].nunique()),
}
with open(OUT/'granular_category_overlap_summary.json','w') as f:json.dump(category_metrics,f,indent=2)
print('GRANULAR CATEGORY METRICS:',category_metrics,flush=True)

# Inferring an exact category-to-area map from SCImago *single-area sources*
# only. Category names observed with conflicting areas are left ambiguous.
single=cat_by_jy[cat_by_jy.n_areas.eq(1)].copy()
single['area_label']=single['area_set'].map(lambda s:next(iter(s)))
map_info=single.groupby('category_list').agg(n_unambiguous_area_names=('area_label','nunique'),n_single_area_occurrences=('journal_id','size'))
consistent_categories=single.groupby('category_list').area_label.first()[map_info.n_unambiguous_area_names.eq(1)]
map_metrics={'n_distinct_granular_categories':int(cat_by_jy.category_list.nunique()),
    'mapped_consistently_from_single_area_sources':int(len(consistent_categories)),
    'category_labels_conflicting_single_area_mapping':int(map_info.n_unambiguous_area_names.gt(1).sum()),
    'category_labels_without_single_area_evidence':int(cat_by_jy.category_list.nunique()-len(map_info)),
}
with open(OUT/'category_to_area_inference_summary.json','w') as f:json.dump(map_metrics,f,indent=2)
print('CAT->AREA INFERENCE METRICS:',map_metrics,flush=True)
print('UNMAPPED CATEGORY LABELS:',sorted(set(cat_by_jy.category_list)-set(map_info.index)),flush=True)
cat_by_jy['category_inferred_area']=cat_by_jy.category_list.map(consistent_categories)
cat_by_jy['is_best_category']=cat_by_jy['pct_average'].eq(cat_by_jy.groupby(['rank_year','journal_id']).pct_average.transform('max'))
bestcat=cat_by_jy[cat_by_jy.is_best_category].copy()
best_areas=bestcat.groupby(['rank_year','journal_id']).category_inferred_area.agg(lambda a:sorted(set(a.dropna())))
# Some sources have multiple categories tied for the highest percentile: preserve all.
best_count=bestcat.groupby(['rank_year','journal_id']).size()
best_area_group=best_areas.apply(lambda x:assign(set(x)) if x else 'unmapped')
best_overlap=pd.DataFrame({'best_category_area_group':best_area_group,'n_best_categories':best_count})
# Shares: classified best-areas may not all belong to either H4 comparison group.
valid=valid.merge(best_overlap,left_on=['year','journal_id'],right_index=True,how='left',validate='many_to_one')
for label, h in [('full_v2',valid),('original_H4_query',valid[valid.original_query_group.ne('other_query')]),('original_H4_boundary',valid[valid.in_measure_window&valid.original_query_group.ne('other_query')])]:
    g=h.best_category_area_group.value_counts(dropna=False)
    print('BEST CATEGORY GROUP',label,'N',len(h),'counts',g.to_dict(),flush=True)
    g.rename_axis('group').rename('papers').to_csv(OUT/f'best_category_area_{label}.csv')

q=valid[valid.original_query_group.ne('other_query')].copy()
q['best_unambiguously_opposite']=(q.original_query_group.eq('group_A_query') & q.best_category_area_group.eq('group_B_only')) | (q.original_query_group.eq('group_B_query') & q.best_category_area_group.eq('group_A_only'))
q['best_same_group']=(q.original_query_group.eq('group_A_query') & q.best_category_area_group.eq('group_A_only')) | (q.original_query_group.eq('group_B_query') & q.best_category_area_group.eq('group_B_only'))
q['best_outside_h4']=q.best_category_area_group.eq('neither')
q['best_ambiguous']=q.best_category_area_group.isin(['both','unmapped'])
best_crosstab=pd.crosstab(q.original_query_group,q.best_category_area_group,margins=True)
best_crosstab.to_csv(OUT/'query_vs_best_category_area.csv')
for prefix, frame in [('all_original_h4',q),('original_h4_boundary',q[q.in_measure_window])]:
    pd.crosstab(frame.original_query_group,frame.best_category_area_group,margins=True).to_csv(OUT/f'{prefix}_by_best_area.csv')
    print('BEST CROSSTAB',prefix,flush=True);print(pd.crosstab(frame.original_query_group,frame.best_category_area_group,margins=True).to_string(),flush=True)
byjournal=q[q.best_unambiguously_opposite|q.best_outside_h4].groupby(['journal_id','title','original_query_group','best_category_area_group'],dropna=False).size().rename('n_papers').sort_values(ascending=False).head(35)
byjournal.to_csv(OUT/'top_best_category_mismatch_journals.csv')
print('TOP BEST CATEGORY MISMATCH:',flush=True);print(byjournal.head(12).to_string(),flush=True)
print('QUERY VS BEST CATEGORY AREA',flush=True);print(best_crosstab.to_string(),flush=True)
print('query N',len(q),'best_same_group',q.best_same_group.sum(),'best_unambiguously_opposite',q.best_unambiguously_opposite.sum(),'best_outside_h4',q.best_outside_h4.sum(),'best_ambiguous',q.best_ambiguous.sum(),flush=True)

# A category can be present among the selected fields but the best-ranking
# category may not belong to the original-query group; the inferred mapping
# above only establishes an alternative under the explicitly limited mapping.
report={
  'v2_matched_papers':len(valid),
  'original_h4_query_papers':int(q.shape[0]),
  'exclusive_alt_h4_papers':int(valid.scimago_area_group.isin(['group_A_only','group_B_only']).sum()),
  'ambiguous_alt_h4_papers':int(valid.scimago_area_group.eq('both').sum()),
  'original_h4_ambiguous_alt_papers':int(q.scimago_area_group.eq('both').sum()),
  'original_h4_exclusive_opposite_papers':int(q.opposite_exclusive.sum()) if 'opposite_exclusive' in q else int(compare_dict['opposite_exclusive_n']),
  'categories':category_metrics,
  'inferred_category_mapping':map_metrics,
  'query_vs_best_category_area':best_crosstab.drop(index='All',errors='ignore').drop(columns='All',errors='ignore').to_dict(),
}
with open(OUT/'feasibility_summary.json','w') as f:json.dump(report,f,indent=2)
print('ALL AUDIT COMPLETE',flush=True)
