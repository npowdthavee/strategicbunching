"""Compare focal boundary exclusions with volume-selected journal exclusions.
See DESIGN.md for rules set before results; no API calls; v2 ranks fixed.
"""
from pathlib import Path
import argparse, importlib.util, hashlib, json, zipfile
import numpy as np
import pandas as pd
from scipy.optimize import linear_sum_assignment
from scipy.sparse import csr_matrix
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

FOCAL=['21100240100','21100828963','26370','28520','62932']
LABELS={'none':'No exclusions','focal_five':'Five boundary journals','top5_thai':'Five largest: Thai volume','matched_all':'Volume matched: all ranks','matched_fit':'Volume matched: fit range','matched_fit_dominant':'Volume matched: mostly in fit range','top5_world':'Five largest: world volume'}

def load_module(bundle):
    s=importlib.util.spec_from_file_location('frozen_bunching',bundle/'baseline_v2_code/bunching_tools.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m

class Fitter:
    """Same least-squares polynomial space and validity rules as frozen fit_counts."""
    def __init__(self,bt):
        self.spec=bt.specification();self.edges,self.centers,self.mask,self.win=bt.design(self.spec)
        x=self.centers;domain=x[self.mask];scaled=(x-(domain.min()+domain.max())/2)/((domain.max()-domain.min())/2)
        v=np.polynomial.polynomial.polyvander(scaled,self.spec['degree'])
        self.projection=np.linalg.lstsq(v[self.mask],np.eye(self.mask.sum()),rcond=None)[0].T@v.T
        self.local=(x>=60)&(x<=90)
    def fit(self,counts):
        c=np.atleast_2d(counts).astype(float);cf=c[:,self.mask]@self.projection
        status=np.full(len(c),'ok',dtype=object)
        status[c.sum(axis=1)<=0]='empty sample'
        status[(c[:,self.mask]>0).sum(axis=1)<6]='too few occupied fitting bins'
        status[(cf[:,self.local]<=0).any(axis=1)]='nonpositive fitted local count'
        observed=c[:,self.win].sum(axis=1);expected=cf[:,self.win].sum(axis=1)
        excess=100*(observed/np.where(expected>0,expected,np.nan)-1);excess[status!='ok']=np.nan
        return dict(n=c.sum(axis=1),observed=observed,expected=expected,excess=excess,status=status)

def make_matrix(p):
    q=p[p.thai_articles.gt(0)&p.running_var.notna()].copy()
    if not q.running_var.between(0,100).all():raise ValueError('Invalid percentile')
    ids=sorted(q.source_id.unique());lookup={v:i for i,v in enumerate(ids)}
    bins=np.minimum(np.floor(q.running_var).astype(int),99)
    mat=np.zeros((len(ids),100));np.add.at(mat,(q.source_id.map(lookup).to_numpy(),bins.to_numpy()),q.thai_articles.to_numpy())
    return ids,mat

def catalog(p,ids,mat):
    q=p[p.source_id.isin(ids)].copy();q['positive_year']=q.world_documents.gt(0)
    g=q.sort_values('year').groupby('source_id')
    c=g.agg(title=('title','last'),world_total=('world_documents','sum'),world_years_positive=('positive_year','sum'),years=('year','nunique'),all_journal=('type',lambda x:x.str.lower().eq('journal').all())).reindex(ids)
    c['thai_total']=mat.sum(axis=1);c['fit_total']=mat[:,60:90].sum(axis=1);c['window_total']=mat[:,75:80].sum(axis=1);c['focal']=c.index.isin(FOCAL)
    return c

def pair_cost(c,targets,pool):
    targets=list(targets);pool=sorted(pool)
    ratios=c.loc[pool,'thai_total'].to_numpy()[None,:]/c.loc[targets,'thai_total'].to_numpy()[:,None]
    cost=np.abs(np.log(ratios));allowed=(ratios>=.5)&(ratios<=2)
    if not len(pool):raise ValueError('Empty comparison pool')
    return targets,pool,cost,allowed

def assignment(c,targets,pool,rng=None):
    targets,pool,cost,allowed=pair_cost(c,targets,pool)
    objective=cost if rng is None else rng.random(cost.shape)
    rows,cols=linear_sum_assignment(np.where(allowed,objective,np.inf))
    if len(rows)!=len(targets) or not allowed[rows,cols].all():raise ValueError('No complete caliper-compliant matching')
    matched=[pool[j] for j in cols]
    pairs=pd.DataFrame({'focal_source_id':[targets[i] for i in rows],'comparison_source_id':matched,'thai_volume_ratio':[c.loc[pool[j],'thai_total']/c.loc[targets[i],'thai_total'] for i,j in zip(rows,cols)]})
    return matched,pairs

def select_sets(c):
    eligible=c[c.all_journal&c.thai_total.gt(0)].copy();nonfocal=eligible[~eligible.focal]
    sets={'none':[],'focal_five':FOCAL,'top5_thai':eligible.sort_values('thai_total',ascending=False,kind='stable').head(5).index.tolist()};pair_tables=[];statuses=[]
    for name,pool in [('matched_all',nonfocal.index),('matched_fit',nonfocal[nonfocal.fit_total.gt(0)].index),('matched_fit_dominant',nonfocal[nonfocal.fit_total.ge(.5*nonfocal.thai_total)].index)]:
        try:
            sets[name],pairs=assignment(c,FOCAL,pool);pairs['comparison']=name;pair_tables.append(pairs);statuses.append({'comparison':name,'status':'ok','candidate_journals':len(pool)})
        except ValueError as e:statuses.append({'comparison':name,'status':str(e),'candidate_journals':len(pool)})
    w=eligible[(eligible.years==10)&(eligible.world_years_positive==10)]
    sets['top5_world']=w.sort_values('world_total',ascending=False,kind='stable').head(5).index.tolist()
    return sets,pd.concat(pair_tables,ignore_index=True) if pair_tables else pd.DataFrame(),pd.DataFrame(statuses),{'any_fit':nonfocal[nonfocal.fit_total.gt(0)].index.tolist(),'mostly_fit':nonfocal[nonfocal.fit_total.ge(.5*nonfocal.thai_total)].index.tolist()}

def pct_interval(x,total):
    valid=x[np.isfinite(x)];n=len(valid)
    return (*np.quantile(valid,[.025,.975]),n) if n>=max(2,.9*total) else (np.nan,np.nan,n)

def bootstrap(mat,indices,fitter,reps,seed):
    rng=np.random.default_rng(seed);J=len(mat);transposed=csr_matrix(mat.T);out={name:np.full(reps,np.nan) for name in indices}
    for start in range(0,reps,64):
        end=min(start+64,reps);weights=rng.multinomial(J,np.full(J,1/J),size=end-start).astype(float);base=(transposed@weights.T).T
        for name,ix in indices.items():
            counts=base-weights[:,ix]@mat[ix] if len(ix) else base
            out[name][start:end]=fitter.fit(counts)['excess']
        if start%512==0:print(f'Bootstrap {end}/{reps}',flush=True)
    return pd.DataFrame(out)

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--bundle',type=Path,default=Path(__file__).resolve().parents[1]);ap.add_argument('--bootstrap',type=int,default=2000);ap.add_argument('--comparison-sets',type=int,default=2000);ap.add_argument('--seed',type=int,default=20261119);args=ap.parse_args()
    if args.bootstrap<100 or args.comparison_sets<100:raise ValueError('Use at least 100 replications/sets; defaults are 2000.')
    out=Path(__file__).resolve().parent/'results';out.mkdir(exist_ok=True)
    src=args.bundle/'quartile_transition_analysis/results/journal_year_panel.csv.gz';p=pd.read_csv(src,dtype={'source_id':str})
    assert p.ranking_definition.eq('v2_reconstructed_best_category_quartile_labels_universe').all();assert p.thai_articles.sum()==174790
    bt=load_module(args.bundle);fitter=Fitter(bt);ids,mat=make_matrix(p);index={v:i for i,v in enumerate(ids)};c=catalog(p,ids,mat)
    assert all(v in c.index for v in FOCAL);assert c.loc[FOCAL,'all_journal'].all()
    c.reset_index().to_csv(out/'journal_catalog.csv',index=False)
    sets,pairs,statuses,pool=select_sets(c);pairs.to_csv(out/'matched_pairs.csv',index=False);statuses.to_csv(out/'selection_status.csv',index=False)
    # Save identities before any exclusion estimates are evaluated.
    (out/'selected_sets.json').write_text(json.dumps(sets,indent=2))
    selection=[]
    for name,chosen in sets.items():
        for sid in chosen:selection.append({'comparison':name,'source_id':sid,**c.loc[sid].to_dict()})
    pd.DataFrame(selection).to_csv(out/'selected_journals.csv',index=False)
    base=mat.sum(axis=0);indices={name:np.array([index[s] for s in chosen],dtype=int) for name,chosen in sets.items()};rows=[]
    for name,ix in indices.items():
        counts=base-mat[ix].sum(axis=0);r=fitter.fit(counts);ref=bt.fit_counts(counts,bt.specification())
        np.testing.assert_allclose(r['excess'][0],ref['excess_pct_expected'],atol=1e-9)
        rows.append(dict(comparison=name,excess_pct=r['excess'][0],observed=r['observed'][0],expected=r['expected'][0],remaining_articles=int(r['n'][0]),removed_articles=int(mat[ix].sum()),removed_window=int(mat[ix,75:80].sum()),removed_fit_bins=int(mat[ix][:,fitter.mask].sum()),focal_overlap=len(set(sets[name])&set(FOCAL)),status=r['status'][0]))
    result=pd.DataFrame(rows);base_est=float(result.loc[result.comparison.eq('none'),'excess_pct'].iloc[0]);focal_est=float(result.loc[result.comparison.eq('focal_five'),'excess_pct'].iloc[0]);result['reduction_pp']=base_est-result.excess_pct
    assert np.isclose(base_est,15.820441388455308,atol=1e-7)
    with zipfile.ZipFile(args.bundle/'saved_v2_results.zip') as z:old=pd.read_csv(z.open('composition/journal_exclusions.csv'))
    old=old[(old.country=='Thailand')&(old.period=='2016-2025')&(old.exclusion=='omit_top5')].iloc[0]
    assert np.isclose(focal_est,old.excess_pct_expected,atol=1e-7)
    draws=bootstrap(mat,indices,fitter,args.bootstrap,args.seed+1);draws.index=np.arange(1,len(draws)+1);draws.index.name='replication';draws.to_csv(out/'joint_journal_bootstrap_draws.csv.gz')
    differences=[]
    for i,row in result.iterrows():
        name=row.comparison;low,high,n=pct_interval(draws[name].to_numpy(),args.bootstrap);result.loc[i,['ci_low','ci_high','valid_reps']]=[low,high,n]
        lo,hi,n=pct_interval((draws['none']-draws[name]).to_numpy(),args.bootstrap);result.loc[i,['reduction_ci_low','reduction_ci_high','reduction_valid_reps']]=[lo,hi,n]
        if name not in ['none','focal_five']:
            lo,hi,n=pct_interval((draws[name]-draws['focal_five']).to_numpy(),args.bootstrap)
            differences.append(dict(comparison=name,additional_reduction_focal_pp=row.excess_pct-focal_est,ci_low=lo,ci_high=hi,valid_reps=n))
    result.to_csv(out/'fixed_exclusion_estimates.csv',index=False);pd.DataFrame(differences).to_csv(out/'focal_vs_comparison_ci.csv',index=False)
    rng=np.random.default_rng(args.seed);random_rows=[];random_pairs=[]
    for iteration in range(1,args.comparison_sets+1):
      for pool_name,pool_ids in pool.items():
        try:chosen,pp=assignment(c,FOCAL,pool_ids,rng)
        except ValueError as e:
            random_rows.append(dict(pool=pool_name,draw=iteration,status=str(e)));continue
        pp['draw']=iteration;pp['pool']=pool_name;random_pairs.append(pp);ix=[index[s] for s in chosen];r=fitter.fit(base-mat[ix].sum(axis=0))
        random_rows.append(dict(pool=pool_name,draw=iteration,set_id=';'.join(sorted(chosen)),excess_pct=r['excess'][0],reduction_pp=base_est-r['excess'][0],removed_articles=int(mat[ix].sum()),removed_window=int(mat[ix,75:80].sum()),min_volume_ratio=pp.thai_volume_ratio.min(),max_volume_ratio=pp.thai_volume_ratio.max(),status=r['status'][0]))
    rd=pd.DataFrame(random_rows);rd.to_csv(out/'comparison_set_estimates.csv',index=False)
    if random_pairs:pd.concat(random_pairs).to_csv(out/'comparison_set_pairs.csv.gz',index=False)
    valid=rd[rd.status.eq('ok')];rv=valid.loc[valid.pool.eq('any_fit'),'excess_pct']
    pool_summaries={}
    for pool_name,g in valid.groupby('pool'):
        pool_summaries[pool_name]=dict(valid_sets=len(g),unique_sets=g.set_id.nunique(),percentiles={str(q):float(g.excess_pct.quantile(q)) for q in [.025,.25,.5,.75,.975]},fraction_at_or_below_focal=float(g.excess_pct.le(focal_est).mean()))
    summary=dict(seed=args.seed,bootstrap_seed=args.seed+1,bootstrap_replications=args.bootstrap,comparison_sets_requested=args.comparison_sets,comparison_sets_valid=len(valid[valid.pool.eq('any_fit')]),unique_valid_sets=valid.loc[valid.pool.eq('any_fit'),'set_id'].nunique(),comparison_pools=pool_summaries,comparison_set_percentiles={str(q):float(rv.quantile(q)) for q in [.025,.25,.5,.75,.975]},fraction_comparison_sets_at_or_below_focal=float((rv<=focal_est).mean()),fraction_at_or_below_focal_note='Descriptive fraction from the stated non-uniform comparison-set generator, NOT a randomisation p-value.',source_clusters=len(ids),focal_removed_articles=int(c.loc[FOCAL,'thai_total'].sum()),focal_removed_window=int(c.loc[FOCAL,'window_total'].sum()),input_sha256={str(path.relative_to(args.bundle)):hashlib.sha256(path.read_bytes()).hexdigest() for path in [src,args.bundle/'baseline_v2_code/bunching_tools.py']},inference='Fixed-list joint source-cluster percentile intervals, conditional on selected lists and fixed ranks; 90% valid-draw threshold; pointwise without multiple-testing adjustment.')
    (out/'summary.json').write_text(json.dumps(summary,indent=2))
    fig,axes=plt.subplots(1,2,figsize=(12,5.2),gridspec_kw={'width_ratios':[1.2,1]})
    for i,row in result.iterrows():
        axes[0].plot([row.ci_low,row.ci_high],[i,i],'k-',lw=1);axes[0].plot(row.excess_pct,i,'ko',ms=4)
    axes[0].set_yticks(range(len(result)),[LABELS[x] for x in result.comparison]);axes[0].invert_yaxis();axes[0].axvline(0,color='.6',ls='--');axes[0].set_xlabel('Excess (%) and 95% journal-bootstrap interval');axes[0].set_title('Fixed exclusion sets')
    axes[1].hist(rv,bins=35,color='.8',edgecolor='white',label='Any presence in fit range');axes[1].hist(valid.loc[valid.pool.eq('mostly_fit'),'excess_pct'],bins=35,histtype='step',color='black',label='At least half in fit range');axes[1].axvline(focal_est,color='black',label='Five boundary journals');axes[1].axvline(base_est,color='black',ls='--',label='No exclusions');axes[1].set_xlabel('Excess after removing five volume-matched journals (%)');axes[1].set_ylabel('Number of generated comparison sets');axes[1].set_title('Comparison-set distribution (not a CI)');axes[1].legend(frameon=False,fontsize=9)
    for ax in axes:ax.spines[['top','right']].set_visible(False)
    fig.tight_layout();fig.savefig(out/'journal_exclusion_comparison.pdf');fig.savefig(out/'journal_exclusion_comparison.png',dpi=170);plt.close(fig)
    print(result.to_string(index=False));print(pd.DataFrame(differences).to_string(index=False));print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
