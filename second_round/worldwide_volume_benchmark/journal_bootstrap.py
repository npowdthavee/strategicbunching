"""Journal-cluster percentile bootstrap for the worldwide-volume diagnostic.

Each draw samples J source IDs with replacement from all eligible journals,
including zero-Thai journals. All eligible years for a source share its weight.
The ranking, coverage rules and area assignments are held fixed; annual/area
calibration ratios and target counts are recomputed with those same weights.
"""
import json
import numpy as np
import pandas as pd
from scipy.sparse import coo_matrix
from check_worldwide_volume import area_list, PERIODS

WINDOWS=[(70,75),(75,76),(75,77),(75,80),(80,85)]
SPECS=[('year',False,False),('year_area',True,False),('local_year',False,True),('local_year_area',True,True)]

class Model:
    def __init__(self,p,field=False,local=False):
        p=p.copy().reset_index(drop=True)
        self.ids=sorted(p.source_id.unique());lookup={v:i for i,v in enumerate(self.ids)}
        p['j']=p.source_id.map(lookup)
        p['area']=p.areas.map(area_list) if field else [['All'] for _ in range(len(p))]
        p['fraction']=1/p.area.str.len();d=p.explode('area')
        cells=pd.MultiIndex.from_frame(d[['year','area']]);g,unique=pd.factorize(cells,sort=True)
        self.cell_year=np.array([v[0] for v in unique]);self.years=np.sort(p.year.unique())
        shape=(len(unique),len(self.ids));j=d.j.to_numpy()
        def matrix(value,mask):
            return coo_matrix((np.asarray(value)[mask],(g[mask],j[mask])),shape=shape).tocsr()
        ref=((d.running_var.ge(60)&d.running_var.lt(70))|(d.running_var.ge(80)&d.running_var.le(90))).to_numpy() if local else np.ones(len(d),bool)
        self.thai=matrix(d.thai_articles*d.fraction,ref)
        self.world=matrix(d.world_documents*d.fraction,ref)
        self.target_world=[];self.target_thai=[]
        for lo,hi in WINDOWS:
            mask=(d.running_var.ge(lo)&d.running_var.lt(hi)).to_numpy()
            self.target_world.append(matrix(d.world_documents*d.fraction,mask))
            self.target_thai.append(matrix(d.thai_articles*d.fraction,mask))
        self.period_masks=[(self.cell_year>=a)&(self.cell_year<=b) for a,b in PERIODS.values()]

    def evaluate(self,weights):
        """Return [period,window,metric(observed,expected),replication]."""
        if weights.ndim==1:weights=weights[:,None]
        numerator=self.thai@weights;denominator=self.world@weights
        rate=np.divide(numerator,denominator,out=np.zeros_like(numerator,dtype=float),where=denominator>0)
        values=np.empty((len(PERIODS),len(WINDOWS),2,weights.shape[1]))
        for k,(wm,tm) in enumerate(zip(self.target_world,self.target_thai)):
            world=wm@weights;thai=tm@weights;expected=world*rate
            unsupported=(world>0)&(denominator<=0)
            for i,mask in enumerate(self.period_masks):
                values[i,k,0]=thai[mask].sum(axis=0)
                values[i,k,1]=expected[mask].sum(axis=0)
                values[i,k,1,np.any(unsupported[mask],axis=0)]=np.nan
        return values

def interval(values):
    valid=np.isfinite(values);n=int(valid.sum())
    # Do not silently provide intervals after extensive unsupported draws.
    if n<.95*len(values):return np.nan,np.nan,n
    lo,hi=np.quantile(values[valid],[.025,.975]);return float(lo),float(hi),n

def run_bootstrap(p,out,reps=2000,seed=20261118):
    if reps<100:raise ValueError('Use at least 100 bootstrap replications (default 2000).')
    models=[Model(p,f,l) for _,f,l in SPECS];J=len(models[0].ids)
    assert all(m.ids==models[0].ids for m in models)
    point=np.stack([m.evaluate(np.ones(J))[...,0] for m in models])
    # [spec,period,window,observed/expected,replication]
    draws=np.empty((*point.shape,reps));rng=np.random.default_rng(seed)
    for start in range(0,reps,32):
        end=min(start+32,reps);weights=rng.multinomial(J,np.full(J,1/J),size=end-start).T.astype(float)
        for k,m in enumerate(models):draws[k,...,start:end]=m.evaluate(weights)
        if start%320==0:print(f'Journal bootstrap: {end}/{reps}',flush=True)
    rows=[];raw=[];contrasts=[]
    for k,(name,_,_) in enumerate(SPECS):
        for i,period in enumerate(PERIODS):
            for w,(lo,hi) in enumerate(WINDOWS):
                obs,ex=point[k,i,w];ob,eb=draws[k,i,w]
                pb=np.divide(ob,eb,out=np.full(reps,np.nan),where=eb>0)*100-100
                estimate=100*(obs/ex-1) if ex>0 else np.nan
                row=dict(benchmark=name,period=period,lower=lo,upper_exclusive=hi,observed=obs,expected=ex,difference=obs-ex,observed_expected_ratio=obs/ex if ex>0 else np.nan,percent_difference=estimate)
                for label,values in [('observed',ob),('expected',eb),('difference',ob-eb),('observed_expected_ratio',pb/100+1),('percent_difference',pb)]:
                    low,high,n=interval(values);row.update({label+'_ci_low':low,label+'_ci_high':high,label+'_valid_reps':n})
                rows.append(row)
                raw.append(pd.DataFrame(dict(replication=np.arange(1,reps+1),benchmark=name,period=period,lower=lo,upper_exclusive=hi,observed=ob,expected=eb,percent_difference=pb)))
        for w,(lo,hi) in enumerate(WINDOWS):
            pre=draws[k,1,w];post=draws[k,2,w]
            a=np.divide(pre[0],pre[1],out=np.full(reps,np.nan),where=pre[1]>0)
            b=np.divide(post[0],post[1],out=np.full(reps,np.nan),where=post[1]>0)
            delta=100*(b-a);low,high,n=interval(delta)
            estimate=100*(point[k,2,w,0]/point[k,2,w,1]-point[k,1,w,0]/point[k,1,w,1])
            contrasts.append(dict(benchmark=name,lower=lo,upper_exclusive=hi,post_minus_pre_pp=estimate,ci_low=low,ci_high=high,valid_reps=n))
    result=pd.DataFrame(rows);result.to_csv(out/'window_comparisons_ci.csv',index=False)
    pd.DataFrame(contrasts).to_csv(out/'period_differences_ci.csv',index=False)
    pd.concat(raw,ignore_index=True).to_csv(out/'journal_bootstrap_draws.csv.gz',index=False)
    metadata=dict(replications=reps,seed=seed,journals=J,method='Journal-cluster nonparametric percentile bootstrap, 2.5th and 97.5th percentiles',unit='SCImago source_id; eligible observed years retained together',sampling_universe='All eligible worldwide journals, including journals with zero Thai articles',calibration='Re-estimated in each replication using the same weights for Thai and worldwide counts',period_difference='Post minus pre percentage excess in each shared replication',fixed='v2 percentiles, subject areas, eligibility rules and observed time span',invalid='No ratio when expected count is zero or a target field lacks calibration support; intervals withheld if fewer than 95% draws valid')
    (out/'bootstrap_metadata.json').write_text(json.dumps(metadata,indent=2))
    plot_ci(result,out)
    print(result[result.lower.eq(75)&result.upper_exclusive.eq(80)][['benchmark','period','percent_difference','percent_difference_ci_low','percent_difference_ci_high']].to_string(index=False))
    print(pd.DataFrame(contrasts).query('lower==75 and upper_exclusive==80').to_string(index=False))
    return result

def plot_ci(result,out):
    import matplotlib.pyplot as plt
    names=[v[0] for v in SPECS];labels=['Year','Year + broad area','Local: year','Local: year + broad area']
    fig,axes=plt.subplots(1,3,figsize=(12,4),sharey=True,sharex=True)
    for ax,period in zip(axes,PERIODS):
        d=result[result.period.eq(period)&result.lower.eq(75)&result.upper_exclusive.eq(80)].set_index('benchmark').loc[names]
        for y,(_,r) in enumerate(d.iterrows()):
            ax.plot([r.percent_difference_ci_low,r.percent_difference_ci_high],[y,y],color='black');ax.plot(r.percent_difference,y,'ko',ms=4)
        ax.axvline(0,color='.6',ls='--',lw=1);ax.set_title(period);ax.set_xlabel('Difference from benchmark (%)');ax.spines[['top','right']].set_visible(False)
    axes[0].set_yticks(range(4),labels);axes[0].invert_yaxis()
    fig.suptitle('75–80 percentile band: estimates and 95% journal-bootstrap intervals',fontsize=12)
    fig.tight_layout();fig.savefig(out/'worldwide_volume_confidence_intervals.pdf');fig.savefig(out/'worldwide_volume_confidence_intervals.png',dpi=160);plt.close(fig)
