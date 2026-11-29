"""Period-contained v2 crossing comparisons; see PERIOD_COMPARISON.md."""
from pathlib import Path
import json,hashlib
import numpy as np
import pandas as pd
from scipy.stats import t
from analyse_quartile_transitions import categories,v2_quartile,RANKING_DEFINITION

PERIODS={'2016-2019':(2016,2019),'2020-2025':(2020,2025)}

def event_years(bounds):
    start,end=bounds
    return range(start+1,end) # [-1,0,+1] wholly within period

def matches(p,strict=False,k=5,min_prior=1):
    rows=[];events=[];audit=[];balance=[]
    for period,bounds in PERIODS.items():
        for year in event_years(bounds):
            win=p[p.year.between(year-1,year+1)]
            n=win.groupby('source_id').size();valid=win.type.str.lower().eq('journal').groupby(win.source_id).all()
            win=win[win.source_id.isin(n.index[n.eq(3)&valid])]
            q=win.pivot(index='source_id',columns='year',values='quartile')
            if not {year-1,year,year+1}.issubset(q.columns):continue
            prior=win[win.year.eq(year-1)].set_index('source_id')
            ids=q.index[q.notna().all(axis=1)&prior.thai_articles.ge(min_prior)&prior.world_documents.gt(0)&prior.sjr.gt(0)]
            prior=prior.loc[ids];q=q.loc[ids]
            f=pd.DataFrame({'log_prior_thai':np.log1p(prior.thai_articles),'log_prior_world':np.log1p(prior.world_documents),'log_prior_sjr':np.log(prior.sjr)})
            cats=prior.categories.map(categories).to_dict()
            indexed=win.sort_values('year').set_index('source_id')
            for direction,before,after in [('upgrade','Q2','Q1'),('downgrade','Q1','Q2')]:
                treated=q.index[q[year-1].eq(before)&q[[year,year+1]].eq(after).all(axis=1)].tolist()
                controls=q.index[q.eq(before).all(axis=1)].tolist()
                if not treated:continue
                scale=f.loc[sorted(set(treated+controls))].std(ddof=0).replace(0,1)
                for j in treated:
                    pool=[c for c in controls if cats[j]&cats[c]]
                    chosen=pd.Series(dtype=float)
                    if pool:
                        delta=(f.loc[pool]-f.loc[j])/scale
                        dist=np.sqrt((delta**2).mean(axis=1)).sort_index().sort_values(kind='stable')
                        chosen=dist[dist<=2]
                        if strict:chosen=chosen[delta.loc[chosen.index,'log_prior_sjr'].abs()<=.25]
                        chosen=chosen.iloc[:k]
                    eid=f'{j}_{year}'
                    audit.append(dict(event=eid,period=period,direction=direction,controls_available=len(chosen)))
                    if len(chosen)<k:continue
                    events.append(dict(event=eid,source_id=j,period=period,year=year,direction=direction,title=prior.loc[j,'title'],prior_thai=prior.loc[j,'thai_articles'],max_distance=chosen.max()))
                    for name in f.columns:balance.append(dict(event=eid,period=period,direction=direction,feature=name,standardised_gap=(f.loc[j,name]-f.loc[chosen.index,name].mean())/scale[name]))
                    for sid,tr,w in [(j,1,1.)]+[(c,0,1/k) for c in chosen.index]:
                        for r in indexed.loc[[sid]].reset_index().itertuples():
                            expected=after if tr and r.year>=year else before
                            assert r.quartile==expected and pd.notna(r.running_var)
                            assert bounds[0]<=r.year<=bounds[1]
                            rows.append(dict(event=eid,source_id=sid,period=period,event_year=year,direction=direction,treated=tr,weight=w,relative_year=r.year-year,quartile=r.quartile,running_var=r.running_var,official_best_quartile=r.official_best_quartile,thai_articles=r.thai_articles,log1p_thai=r.log1p_thai,thai_per_10000_national=r.thai_per_10000_national,thai_per_1000_world=r.thai_per_1000_world,world_denominator_flag=r.world_denominator_flag))
    return pd.DataFrame(rows),pd.DataFrame(events),pd.DataFrame(audit),pd.DataFrame(balance)

def joint_contrast(d):
    """Two period-specific event-FE slopes; common journal clusters for difference."""
    assert np.isfinite(d[['value','weight']].to_numpy()).all()
    sums=d.groupby(['event','treated']).weight.sum();assert len(sums)==2*d.event.nunique() and np.allclose(sums,1)
    means=(d.value*d.weight).groupby(d.event).sum()/2
    y=d.value.to_numpy()-d.event.map(means).to_numpy();w=d.weight.to_numpy()
    post=d.period.eq('2020-2025').to_numpy();x=d.treated.to_numpy()-.5
    X=np.column_stack([x*(~post),x*post]);bread=np.linalg.inv(X.T@(w[:,None]*X))
    beta=bread@(X.T@(w*y));u=y-X@beta
    scores=pd.DataFrame(X*(w*u)[:,None]).groupby(d.source_id.to_numpy()).sum().to_numpy()
    g=len(scores);cov=bread@(scores.T@scores)@bread*g/(g-1)
    out=[]
    for label,c in [('2016-2019',np.array([1.,0.])),('2020-2025',np.array([0.,1.])),('post_minus_pre',np.array([-1.,1.]))]:
        value=float(c@beta);se=float(np.sqrt(max(0,c@cov@c)));crit=t.ppf(.975,g-1)
        out.append(dict(comparison=label,estimate=value,se=se,ci_low=value-crit*se,ci_high=value+crit*se,p_value=2*t.sf(abs(value/se),g-1) if se else np.nan,pre_events=d[d.period.eq('2016-2019')].event.nunique(),post_events=d[d.period.eq('2020-2025')].event.nunique(),unique_journal_clusters=g,covariance_pre_post=float(cov[0,1])))
    return out

def estimate(m):
    results=[]
    for direction in ['upgrade','downgrade']:
        for outcome in ['log1p_thai','thai_articles','thai_per_10000_national','thai_per_1000_world']:
            d=m[m.direction.eq(direction)].copy()
            if outcome=='thai_per_1000_world':d=d[~d.event.isin(d.loc[d.world_denominator_flag,'event'])]
            for horizon in [0,1]:
                wide=d.pivot(index=['event','source_id','period','treated','weight'],columns='relative_year',values=outcome)
                rows=(wide[horizon]-wide[-1]).rename('value').reset_index()
                if rows.period.nunique()<2:continue
                for r in joint_contrast(rows):results.append(dict(direction=direction,outcome=outcome,horizon=horizon,**r))
    return pd.DataFrame(results)

def main():
    base=Path(__file__).resolve().parent;out=base/'period_results';out.mkdir(exist_ok=True)
    src=base/'results/journal_year_panel.csv.gz';p=pd.read_csv(src,dtype={'source_id':str})
    assert p.ranking_definition.eq(RANKING_DEFINITION).all()
    valid=p.running_var.notna();assert v2_quartile(p.loc[valid,'running_var']).eq(p.loc[valid,'quartile']).all()
    results=[]
    for label,strict in [('main',False),('strict_sjr',True)]:
        print('Running',label,flush=True)
        m,e,a,b=matches(p,strict)
        m.to_csv(out/f'{label}_matched_panel.csv.gz',index=False);e.to_csv(out/f'{label}_events.csv',index=False);a.to_csv(out/f'{label}_selection.csv',index=False);b.to_csv(out/f'{label}_balance.csv',index=False)
        r=estimate(m);r['specification']=label;results.append(r)
        print(r[(r.horizon==1)&r.outcome.isin(['thai_articles','log1p_thai'])].to_string(index=False),flush=True)
    pd.concat(results).to_csv(out/'period_estimates.csv',index=False)
    (out/'settings.json').write_text(json.dumps(dict(periods=PERIODS,event_years={x:list(event_years(y)) for x,y in PERIODS.items()},relative_years=[-1,0,1],primary_horizon=1,controls=5,min_prior_thai_articles=1,caliper_RMS_SD=2,strict_prior_sjr_caliper=.25,ranking_definition=RANKING_DEFINITION,panel_sha256=hashlib.sha256(src.read_bytes()).hexdigest(),inference='Joint event-FE slopes with journal-cluster sandwich; conditional on matches; post-pre includes covariance from journals reused across periods; exploratory, no multiple-testing adjustment.'),indent=2))
if __name__=='__main__':main()
