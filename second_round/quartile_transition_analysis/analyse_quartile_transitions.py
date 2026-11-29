"""Exploratory matched journal transition analysis. See README.md for estimands/limits."""
from pathlib import Path
import argparse, importlib.util, json, re, hashlib
import numpy as np
import pandas as pd
from scipy.stats import t
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

REL=np.arange(-3,3)
RANKING_DEFINITION='v2_reconstructed_best_category_quartile_labels_universe'

def v2_quartile(values):
    return pd.cut(values,[-np.inf,25,50,75,np.inf],right=False,labels=['Q4','Q3','Q2','Q1']).astype('string')


def categories(s):
    return {re.sub(r'\s*\(Q[1-4]\)', '', x).strip() for x in str(s).split(';') if x.strip()}

def clean_transition(q, before, after):
    return list(q)==[before]*3+[after]*3

def contrast(rows):
    """Weighted event-FE contrast, journal-cluster sandwich conditional on matches.
    Each event has treated weight 1 and control weights summing to 1.
    rows: event, source_id, treated, weight, value. Missing values prohibited.
    """
    d=rows.copy()
    assert np.isfinite(d[['weight','value']].to_numpy()).all()
    sums=d.groupby(['event','treated']).weight.sum()
    assert np.allclose(sums,1)
    assert len(sums)==2*d.event.nunique()
    means=(d.weight*d.value).groupby(d.event).sum()/2
    x=d.treated.to_numpy()-.5
    y=d.value.to_numpy()-d.event.map(means).to_numpy()
    w=d.weight.to_numpy()
    bread=np.sum(w*x*x)
    beta=np.sum(w*x*y)/bread
    residual=y-beta*x
    scores=pd.Series(w*x*residual).groupby(d.source_id.to_numpy()).sum()
    g=len(scores)
    se=np.sqrt(g/(g-1)*np.sum(scores**2))/bread if g>1 else np.nan
    crit=t.ppf(.975,g-1)
    p=2*t.sf(abs(beta/se),g-1) if se>0 else (0. if beta else 1.)
    return dict(estimate=float(beta),se=float(se),ci_low=float(beta-crit*se),ci_high=float(beta+crit*se),p_value=float(p),events=d.event.nunique(),journals=g)

def build_panel(bundle,out):
    raw=bundle/'raw_data'; module=bundle/'baseline_v2_code/bunching_tools.py'
    spec=importlib.util.spec_from_file_location('bt',module); bt=importlib.util.module_from_spec(spec); spec.loader.exec_module(bt)
    papers,_=bt.audit_inputs(raw,out/'input_validation')
    papers=papers[papers.affil_country.eq('Thailand')].copy()
    ranks,_=bt.load_rankings(raw,range(2016,2026),rank_universe='quartile_labels')
    matched=bt.match_rankings(papers,ranks,audit_out=out/'input_validation')
    matched=matched[matched.running_var.notna()].copy()
    assert len(papers)==183419 and len(matched)==174790
    matched['source_id']=matched.journal_id.str.removeprefix('source:')
    counts=matched.groupby(['source_id','year']).size().rename('thai_articles').reset_index()
    annual=[]
    for year in range(2016,2026):
        d=pd.read_csv(raw/f'scimagojr {year}.csv',sep=';',dtype=str).fillna('')
        d=d.rename(columns={'Sourceid':'source_id','Title':'title','Type':'type','SJR Best Quartile':'quartile','Categories':'categories',f'Total Docs. ({year})':'world_documents','SJR':'sjr'})
        d['year']=year
        d['world_documents']=pd.to_numeric(d.world_documents,errors='raise')
        d['sjr']=pd.to_numeric(d.sjr.str.replace(',','.'),errors='coerce')
        assert not d.source_id.duplicated().any()
        annual.append(d[['source_id','year','title','type','quartile','categories','world_documents','sjr']])
    p=pd.concat(annual).merge(counts,on=['source_id','year'],how='left',validate='one_to_one')
    p=p.rename(columns={'quartile':'official_best_quartile'})
    running=ranks[['rank_year','journal_id','pct_average']].copy()
    running['source_id']=running.journal_id.str.removeprefix('source:')
    running=running.rename(columns={'rank_year':'year','pct_average':'running_var'})
    p=p.merge(running[['source_id','year','running_var']],on=['source_id','year'],how='left',validate='one_to_one')
    p['quartile']=v2_quartile(p.running_var)
    p['ranking_definition']=RANKING_DEFINITION
    # This is exactly match_rankings(...).reconstructed_q in the fixed v2 module.
    check=matched[['source_id','year','running_var','reconstructed_q']].merge(p[['source_id','year','running_var','quartile']],on=['source_id','year'],validate='many_to_one',suffixes=('_paper','_journal'))
    assert np.allclose(check.running_var_paper,check.running_var_journal)
    assert check.reconstructed_q.eq(check.quartile).all()
    p['thai_articles']=p.thai_articles.fillna(0)
    p['thai_per_10000_national']=10000*p.thai_articles/p.year.map(papers.groupby('year').size())
    p['thai_per_1000_world']=1000*p.thai_articles/p.world_documents.replace(0,np.nan)
    p['log1p_thai']=np.log1p(p.thai_articles)
    p['world_denominator_flag']=(p.world_documents.le(0)|p.thai_articles.gt(p.world_documents))
    p.to_csv(out/'journal_year_panel.csv.gz',index=False)
    paths=[module,raw/'papers_thailand.csv',*sorted(raw.glob('scimagojr *.csv'))]
    (out/'input_sha256.json').write_text(json.dumps({str(x.relative_to(bundle)):hashlib.sha256(x.read_bytes()).hexdigest() for x in paths},indent=2))
    return p

def match_events(p,k=5,min_pre=1,caliper=2,sjr_caliper=None):
    matches=[]; events=[]; balance=[]; audit=[]
    for year in range(2019,2024):
        window=p[p.year.between(year-3,year+2)]
        # Vectorised eligibility/features; materialise tiny journal frames only for chosen matches.
        sizes=window.groupby('source_id').size()
        valid_type=window.type.str.lower().eq('journal').groupby(window.source_id).all()
        ids=sizes.index[(sizes==6)&valid_type]
        window=window[window.source_id.isin(ids)]
        q=window.pivot(index='source_id',columns='year',values='quartile')
        thai=window.pivot(index='source_id',columns='year',values='thai_articles')
        world=window.pivot(index='source_id',columns='year',values='world_documents')
        sjr=window.pivot(index='source_id',columns='year',values='sjr')
        prior=[year-3,year-2,year-1]
        if not set(range(year-3,year+3)).issubset(q.columns):continue
        eligible=q.notna().all(axis=1)&(thai[prior].mean(axis=1)>=min_pre)&world[prior].gt(0).all(axis=1)&sjr[prior].gt(0).all(axis=1)
        f=pd.DataFrame({'log_pre_thai':np.log1p(thai[prior].mean(axis=1)),
            'log_pre_world':np.log1p(world[prior].mean(axis=1)),
            'log_prior_sjr':np.log(sjr[year-1].where(sjr[year-1]>0)),
            'pre_log_trend':(np.log1p(thai[year-1])-np.log1p(thai[year-3]))/2}).loc[eligible]
        features=f.to_dict('index')
        cat_series=window[window.year.eq(year-1)].set_index('source_id').categories
        cats={j:categories(cat_series.loc[j]) for j in f.index}
        indexed=window.sort_values('year').set_index('source_id')
        class Frames:
            def __getitem__(self,key):return indexed.loc[[key]].reset_index()
        groups=Frames()
        for direction,before,after in [('upgrade','Q2','Q1'),('downgrade','Q1','Q2')]:
            qq=q.loc[f.index]
            treated=qq.index[qq[prior].eq(before).all(axis=1)&qq[[year,year+1,year+2]].eq(after).all(axis=1)].tolist()
            controls=qq.index[qq.eq(before).all(axis=1)].tolist()
            if not treated:continue
            scale=f.loc[sorted(set(treated+controls))].std(ddof=0).replace(0,1)
            for j in treated:
                pool=[c for c in controls if cats[j]&cats[c]]
                if pool:
                    delta=(f.loc[pool]-f.loc[j])/scale
                    dist=np.sqrt((delta**2).mean(axis=1)).sort_index().sort_values(kind='stable')
                    eligible=dist[dist<=caliper]
                    if sjr_caliper is not None:
                        eligible=eligible[delta.loc[eligible.index,"log_prior_sjr"].abs()<=sjr_caliper]
                    chosen=eligible.iloc[:k]
                else:chosen=pd.Series(dtype=float)
                audit.append(dict(event=f'{j}_{year}',source_id=j,year=year,direction=direction,eligible_controls=len(pool),selected_controls=len(chosen)))
                if len(chosen)<k:continue
                eid=f'{j}_{year}'; g=groups[j]
                events.append(dict(event=eid,source_id=j,title=g.title.iloc[3],year=year,direction=direction,pre_thai_mean=g.thai_articles.iloc[:3].mean(),max_distance=chosen.max(),percentile_before=g.running_var.iloc[2] if 'running_var' in g else np.nan,percentile_at_transition=g.running_var.iloc[3] if 'running_var' in g else np.nan))
                for sid,tr,weight in [(j,1,1.)]+[(c,0,1/k) for c in chosen.index]:
                    for r in groups[sid].itertuples():
                        matches.append(dict(event=eid,event_year=year,direction=direction,source_id=sid,treated=tr,weight=weight,relative_year=r.year-year,thai_articles=r.thai_articles,log1p_thai=r.log1p_thai,thai_per_10000_national=r.thai_per_10000_national,thai_per_1000_world=r.thai_per_1000_world,world_denominator_flag=r.world_denominator_flag,quartile=r.quartile,running_var=getattr(r,'running_var',np.nan),official_best_quartile=getattr(r,'official_best_quartile','')))
                for name in f.columns:
                    balance.append(dict(event=eid,direction=direction,feature=name,standardised_gap=(f.loc[j,name]-f.loc[chosen.index,name].mean())/scale[name]))
    return pd.DataFrame(matches),pd.DataFrame(events),pd.DataFrame(balance),pd.DataFrame(audit)

def estimates(m):
    output=[]
    for direction in ['upgrade','downgrade']:
        sub=m[m.direction.eq(direction)]
        for outcome in ['log1p_thai','thai_articles','thai_per_10000_national','thai_per_1000_world']:
            d=sub.copy()
            if outcome=='thai_per_1000_world':
                bad=d.loc[d.world_denominator_flag,'event'].unique()
                d=d[~d.event.isin(bad)] # common, valid event set across its entire trajectory
            if d.empty:continue
            wide=d.pivot(index=['event','source_id','treated','weight'],columns='relative_year',values=outcome)
            assert wide.notna().all().all()
            for period in [-3,-2,0,1,2,'post_1_2']:
                val=wide[[1,2]].mean(axis=1)-wide[-1] if period=='post_1_2' else wide[period]-wide[-1]
                rows=val.rename('value').reset_index()
                result=contrast(rows)
                output.append(dict(direction=direction,outcome=outcome,period=str(period),**result))
    return pd.DataFrame(output)

def main():
    a=argparse.ArgumentParser();a.add_argument('--bundle',type=Path,default=Path(__file__).resolve().parents[1]);a.add_argument('--rebuild-panel',action='store_true');a.add_argument('--out',type=Path);a.add_argument('--min-pre',type=float,default=1);a.add_argument('--controls',type=int,default=5);args=a.parse_args()
    out=args.out or Path(__file__).resolve().parent/'results';out.mkdir(exist_ok=True)
    cache=out/'journal_year_panel.csv.gz'
    if cache.exists() and not args.rebuild_panel:
        p=pd.read_csv(cache,dtype={'source_id':str})
        if 'ranking_definition' not in p or not p.ranking_definition.eq(RANKING_DEFINITION).all():
            raise ValueError('Cached panel is not the v2 percentile definition; use --rebuild-panel.')
    else:p=build_panel(args.bundle,out)
    m,e,b,audit=match_events(p,args.controls,args.min_pre)
    if m.empty:raise RuntimeError('No eligible matched events')
    assert m.running_var.notna().all()
    assert v2_quartile(m.running_var).eq(m.quartile).all()
    for direction,before,after in [('upgrade','Q2','Q1'),('downgrade','Q1','Q2')]:
        z=m[m.direction.eq(direction)]
        expected=np.where(z.treated.eq(1)&z.relative_year.ge(0),after,before)
        assert z.quartile.eq(expected).all()
    m.to_csv(out/'matched_event_panel.csv.gz',index=False);e.to_csv(out/'events.csv',index=False);b.to_csv(out/'matching_balance.csv',index=False);audit.to_csv(out/'event_selection.csv',index=False)
    res=estimates(m);res.to_csv(out/'estimates.csv',index=False)
    sensitivity=[]
    for label,ms in [('exclude_sustainability_events',m[~m.event.isin(e.loc[e.source_id.eq('21100240100'),'event'])]),('exclude_sustainability_entirely',m[~m.event.isin(m.loc[m.source_id.eq('21100240100'),'event'])])]:
        r=estimates(ms);r['specification']=label;sensitivity.append(r)
    for threshold in [0,5]:
        mm,ee,bb,aa=match_events(p,args.controls,threshold)
        if len(mm):
            r=estimates(mm);r['specification']=f'min_pre_{threshold}';sensitivity.append(r)
    pd.concat(sensitivity).to_csv(out/'sensitivity_estimates.csv',index=False)
    # Added after detecting baseline SJR imbalance in the first matched run.
    tight,te,tb,ta=match_events(p,args.controls,args.min_pre,sjr_caliper=.25)
    if len(tight):
        estimates(tight).to_csv(out/'strict_sjr_estimates.csv',index=False)
        tb.to_csv(out/'strict_sjr_balance.csv',index=False)
        te.to_csv(out/'strict_sjr_events.csv',index=False)
    summary=dict(ranking_definition=RANKING_DEFINITION,settings=dict(pre_years=[-3,-2,-1],post_years=[0,1,2],main_post_years=[1,2],baseline=-1,controls=args.controls,min_pre_mean=args.min_pre,caliper_RMS_SD=2),events_by_direction=e.direction.value_counts().to_dict(),unique_treated_journals=e.groupby('direction').source_id.nunique().to_dict(),balance_mean=b.groupby(['direction','feature']).standardised_gap.mean().to_dict().__str__(),inference='Exploratory matched comparisons; journal-cluster robust t intervals, conditional on selected matches; no multiplicity correction; not causal.')
    (out/'summary.json').write_text(json.dumps(summary,indent=2))
    fig,axes=plt.subplots(1,2,figsize=(10,4),sharey=True)
    for ax,direction in zip(axes,['upgrade','downgrade']):
        q=res[(res.direction==direction)&(res.outcome=='log1p_thai')&res.period.ne('post_1_2')].copy();q['x']=q.period.astype(int);q=q.sort_values('x')
        ax.errorbar(q.x,q.estimate,yerr=[q.estimate-q.ci_low,q.ci_high-q.estimate],fmt='o-',color='black',capsize=3)
        ax.scatter([-1],[0],facecolors='white',edgecolors='black');ax.axhline(0,color='.6',lw=.8);ax.axvline(-.5,color='.6',ls='--');ax.set_xticks(REL);ax.set_xlabel('Years relative to v2 percentile crossing');ax.set_title(f'{direction.capitalize()} ({sum(e.direction==direction)} events)');ax.spines[['top','right']].set_visible(False)
    axes[0].set_ylabel('Matched difference in change in log(1 + Thai articles)')
    fig.tight_layout();fig.savefig(out/'transition_event_plot.pdf');fig.savefig(out/'transition_event_plot.png',dpi=160);plt.close(fig)
    print(json.dumps(summary,indent=2));print(res[res.period=='post_1_2'].to_string(index=False),flush=True)
if __name__=='__main__':main()
