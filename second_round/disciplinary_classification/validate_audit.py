"""Reconcile exported disciplinary-classification feasibility tables."""
from pathlib import Path
import json
import pandas as pd
root=Path(__file__).parent/'results'
s=lambda name:json.loads((root/name).read_text())
summary=pd.read_csv(root/'overlap_summary.csv').set_index('sample')
q=s('h4_disagreement_summary.json')
c=s('granular_category_overlap_summary.json')
m=s('category_to_area_inference_summary.json')
cross=pd.read_csv(root/'h4_query_vs_scimago_area_crosstab.csv').set_index('original_query_group')
best=pd.read_csv(root/'query_vs_best_category_area.csv').set_index('original_query_group')
assert summary.loc['all_v2_matched','N']==174790
assert summary.loc['original_h4_query_sample','N']==68002
assert summary.loc['boundary_75_80','N']==16108
assert summary.loc['original_h4_query_sample',['group_A_only','group_B_only','both','neither']].sum()==68002
assert summary.loc['original_h4_query_sample','both']==3647
assert summary.loc['original_h4_query_boundary_75_80','both']==234
assert cross.loc['All','All']==174790
assert cross.loc['group_A_query','All']==13001
assert cross.loc['group_B_query','All']==55001
assert q['opposite_exclusive_n']==21
assert c['eligible_matched_journal_years']==48693
assert c['journal_years_multiple_granular_categories']==36449
assert c['paper_records_multiple_granular_categories']==121188
assert m['mapped_consistently_from_single_area_sources']==306
assert best.loc['All','All']==68002
assert best.loc['group_A_query','group_A_only']+best.loc['group_B_query','group_B_only']==54495
assert best.loc['group_A_query','group_B_only']+best.loc['group_B_query','group_A_only']==1983
assert best.loc['All','neither']==11520
print('All 15 validation checks passed.')
