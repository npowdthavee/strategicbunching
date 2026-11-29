"""Independent pre-period rank and fit verification; does not import bunching_tools."""
from pathlib import Path
import re,json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

root=Path(__file__).resolve().parent
out=root/'preperiod_independent_check';out.mkdir(exist_ok=True)
papers=pd.read_csv(root/'coefficient_audit/publication_percentile_comparison.csv')
papers=papers[papers.year.between(2016,2019)&papers.revised_included].copy()
assert len(papers)==47684
ranks={}; examples=[];years=[];checks=[]
for year in range(2016,2026):
    raw=pd.read_csv(root/f'audit_inputs/Scimagojr/scimagojr {year}.csv',sep=';',dtype=str).fillna('')
    raw.columns=[re.sub(r'\s+','_',c.strip().lower()) for c in raw.columns]
    if 'sourceid' in raw:raw=raw.rename(columns={'sourceid':'source_id'})
    entries=[]
    for r in raw.itertuples(index=False):
        try:score=float(r.sjr.replace(',','.'))
        except ValueError:continue
        if not np.isfinite(score):continue
        for cat in r.categories.split(';'):
            cat=cat.strip()
            labelled=cat.endswith(('(Q1)','(Q2)','(Q3)','(Q4)'))
            category=cat[:-4].strip() if labelled else cat
            if category:entries.append((r.source_id,r.title,r.type,r.sjr_best_quartile,score,category,labelled))
    c=pd.DataFrame(entries,columns=['source_id','title','type','official_q','score','category','labelled'])
    assert not c.duplicated(['source_id','category']).any()
    years.append(dict(year=year,all_entries=len(c),unlabelled_entries=int((~c.labelled).sum()),unlabelled_pct=100*(~c.labelled).mean()))
    if year>2019:continue
    for mode in ['all_scored','labelled']:
        selected=c if mode=='all_scored' else c[c.labelled]
        percat=[]
        for category,g in selected.groupby('category'):
            values=np.sort(g.score.to_numpy())
            x=g.score.to_numpy()
            # Average tied rank counted directly, without pandas rank().
            rank=(np.searchsorted(values,x,side='left')+1+np.searchsorted(values,x,side='right'))/2
            g=g.copy();g['pct']=100*rank/len(values);g['rank_position']=rank;g['category_n']=len(values)
            percat.append(g)
        scored=pd.concat(percat,ignore_index=True)
        best=scored.groupby('source_id').pct.max()
        ranks[(year,mode)]={'source:'+str(k):v for k,v in best.items()}
        example=scored[scored.title.eq('Journal of High Energy Physics')].copy()
        example['year']=year;example['mode']=mode
        examples.append(example)
        if year==2018:
            for cat in example.category:
                g=c[c.category.eq(cat)];v=example[example.category.eq(cat)].iloc[0].score
                checks.append(dict(year=year,mode=mode,category=cat,all_n=len(g),labelled_n=int(g.labelled.sum()),
                   removed_below=int((~g.labelled&g.score.lt(v)).sum()),removed_equal=int((~g.labelled&g.score.eq(v)).sum()),removed_above=int((~g.labelled&g.score.gt(v)).sum())))
                g[~g.labelled].to_csv(out/f'removed_JHEP_category_2018_{mode}.csv',index=False)
    print('Completed independent rankings',year,flush=True)
for mode,col in [('all_scored','all_scored_pct'),('labelled','quartile_label_pct')]:
    papers[mode]=[ranks[(yr,mode)][j] for yr,j in zip(papers.year,papers.journal_id)]
    err=(papers[mode]-papers[col]).abs().max()
    assert err<1e-10,(mode,err)
    print('Maximum percentile discrepancy',mode,err,flush=True)

edges=np.arange(101);x=edges[:-1]+.5
fit=((x>=60)&(x<70))|((x>=80)&(x<90));window=(x>=75)&(x<80)
X=np.column_stack([((x-75)/15)**i for i in range(5)])
rows=[];hist={};pred={}
for mode in ['all_scored','labelled']:
    y=np.histogram(papers[mode],bins=edges)[0]
    coef=np.linalg.lstsq(X[fit],y[fit],rcond=None)[0]
    cf=X@coef
    observed=y[window].sum();expected=cf[window].sum();B=observed-expected
    rows.append(dict(mode=mode,n=len(papers),observed=int(observed),expected=float(expected),B=float(B),b=float(5*B/expected),excess_pct=float(100*B/expected)))
    hist[mode]=y;pred[mode]=cf
res=pd.DataFrame(rows);res.to_csv(out/'independent_estimates.csv',index=False)
histogram=pd.DataFrame({'bin_left':edges[:-1],'bin_center':x,'old_count':hist['all_scored'],'new_count':hist['labelled'],'old_fitted':pred['all_scored'],'new_fitted':pred['labelled'],'used_in_fit':fit,'measurement_window':window})
weights=X[window].sum(axis=0)@np.linalg.pinv(X[fit])
histogram['benchmark_weight']=0.;histogram.loc[fit,'benchmark_weight']=weights
histogram['benchmark_change_contribution']=histogram.benchmark_weight*(histogram.new_count-histogram.old_count)
assert abs(histogram.benchmark_change_contribution.sum()-(res.iloc[1].expected-res.iloc[0].expected))<1e-8
histogram.to_csv(out/'bin_counts_and_fitted_benchmarks.csv',index=False)
parts=[]
for mode in ['all_scored','labelled']:
    q=papers[papers[mode].ge(75)&papers[mode].lt(80)].groupby('sjr_best_quartile').size().rename('count').reset_index()
    q['mode']=mode;parts.append(q)
pd.concat(parts).to_csv(out/'window_official_quartile_composition.csv',index=False)
pd.DataFrame(years).to_csv(out/'unlabelled_entries_by_year.csv',index=False)
pd.concat(examples).to_csv(out/'JHEP_category_rank_example.csv',index=False)
(out/'JHEP_2018_removal_counts.json').write_text(json.dumps(checks,indent=2))

fig,axs=plt.subplots(1,2,figsize=(11,4.2),sharex=True,sharey=True)
for ax,mode,title in zip(axs,['all_scored','labelled'],['Earlier percentile construction','Revised percentile construction']):
    local=(x>=60)&(x<90)
    ax.axvspan(70,80,color='.92',zorder=0)
    ax.bar(x[local],hist[mode][local],width=.9,color='.75',edgecolor='.3',linewidth=.35)
    ax.bar(x[window],hist[mode][window],width=.9,color='.3',edgecolor='black',linewidth=.35)
    ax.plot(x[local],pred[mode][local],'k--',lw=1.5,label='Fitted benchmark')
    ax.axvline(75,color='black',lw=1)
    ax.set_title(title,fontsize=12);ax.set_xlabel('Reconstructed best-category percentile')
    row=res[res['mode'].eq(mode)].iloc[0]
    ax.text(.04,.96,f'Observed 75–80: {row.observed:,.0f}\nFitted 75–80: {row.expected:,.0f}\nExcess: {row.excess_pct:.2f}%',transform=ax.transAxes,va='top',fontsize=10,bbox={'facecolor':'white','edgecolor':'none','alpha':.9})
    ax.set_xlim(60,90);ax.spines[['top','right']].set_visible(False)
axs[0].set_ylabel('Thai publication count')
axs[1].legend(loc='lower right',frameon=False,fontsize=9)
fig.suptitle('Thailand, 2016–2019: identical 47,684-publication sample',fontsize=13)
fig.tight_layout(rect=(0,0,1,.96))
fig.savefig(out/'preperiod_distribution_comparison.pdf',bbox_inches='tight')
fig.savefig(out/'preperiod_distribution_comparison.png',dpi=160,bbox_inches='tight')
plt.close(fig)
print(res.to_string(index=False))
print(pd.concat(examples).query('year==2018').to_string(index=False))
print(json.dumps(checks,indent=2))
print(pd.DataFrame(years).to_string(index=False))
print('LARGEST BIN CONTRIBUTIONS TO BENCHMARK CHANGE')
print(histogram.loc[fit].sort_values('benchmark_change_contribution').head(8).to_string(index=False))
print('OFFICIAL LABELS IN WINDOW')
print(pd.concat(parts).to_string(index=False))
