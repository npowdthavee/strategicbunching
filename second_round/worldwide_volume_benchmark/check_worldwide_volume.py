"""Descriptive worldwide-volume benchmark; no API requests or causal inference."""
from pathlib import Path
import argparse,json,hashlib
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

PERIODS={'2016-2025':(2016,2025),'2016-2019':(2016,2019),'2020-2025':(2020,2025)}

def area_list(value):
    return sorted(set(x.strip() for x in str(value).split(';') if x.strip())) if pd.notna(value) and str(value).strip() else ['Unspecified']

def expected_counts(p,by_area=False,local=False):
    """Fractional field allocation conserves worldwide and Thai totals.
    Local rates use only [60,70) and [80,90]; estimates returned for every row.
    """
    d=p.copy();d['row_id']=np.arange(len(d))
    d['area']=d.areas.map(area_list) if by_area else [['All fields'] for _ in range(len(d))]
    d['fraction']=1/d.area.str.len();d=d.explode('area')
    d['thai_part']=d.thai_articles*d.fraction;d['world_part']=d.world_documents*d.fraction
    ref=((d.running_var.ge(60)&d.running_var.lt(70))|(d.running_var.ge(80)&d.running_var.le(90))) if local else pd.Series(True,index=d.index)
    rates=d.loc[ref].groupby(['year','area'])[['thai_part','world_part']].sum()
    rates['rate']=rates.thai_part/rates.world_part.replace(0,np.nan)
    d=d.merge(rates[['rate']],on=['year','area'],how='left',validate='many_to_one')
    d['expected_part']=d.world_part*d.rate
    # A field with no reference support is unknown, not zero.
    agg=d.groupby('row_id').agg(expected=('expected_part','sum'),complete=('expected_part',lambda x:x.notna().all()))
    agg.loc[~agg.complete,'expected']=np.nan
    values=agg.expected.reindex(range(len(p))).to_numpy()
    if not local:assert np.isclose(np.sum(values),p.thai_articles.sum(),rtol=1e-10)
    return values,rates.reset_index()

def summarise(p,name):
    rows=[]
    for period,(start,end) in PERIODS.items():
        d=p[p.year.between(start,end)]
        for lo,hi in [(70,75),(75,76),(75,77),(75,80),(80,85)]:
            z=d[d.running_var.ge(lo)&d.running_var.lt(hi)]
            valid=z.expected.notna();s=z[valid];obs=s.thai_articles.sum();ex=s.expected.sum()
            rows.append(dict(benchmark=name,period=period,lower=lo,upper_exclusive=hi,observed=float(obs),expected=float(ex),difference=float(obs-ex),observed_expected_ratio=float(obs/ex) if ex>0 else np.nan,percent_difference=100*(obs/ex-1) if ex>0 else np.nan,journal_years=len(s),journals=s.source_id.nunique(),uncovered_journal_years=int((~valid).sum()),uncovered_thai_articles=float(z.loc[~valid,'thai_articles'].sum())))
    return pd.DataFrame(rows)

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--bundle',type=Path,default=Path(__file__).resolve().parents[1]);ap.add_argument('--bootstrap',type=int,default=2000,help='Journal bootstrap replications; 0 for point estimates only');ap.add_argument('--seed',type=int,default=20261118);args=ap.parse_args()
    out=Path(__file__).resolve().parent/'results';out.mkdir(exist_ok=True)
    src=args.bundle/'quartile_transition_analysis/results/journal_year_panel.csv.gz'
    p=pd.read_csv(src,dtype={'source_id':str});assert p.ranking_definition.eq('v2_reconstructed_best_category_quartile_labels_universe').all()
    assert p.thai_articles.sum()==174790 and not p.duplicated(['source_id','year']).any()
    meta=[]
    for yr in range(2016,2026):
        d=pd.read_csv(args.bundle/'raw_data'/f'scimagojr {yr}.csv',sep=';',dtype=str,usecols=['Sourceid','Areas'])
        d=d.rename(columns={'Sourceid':'source_id','Areas':'areas'});d['year']=yr;meta.append(d)
    p=p.merge(pd.concat(meta),on=['source_id','year'],how='left',validate='one_to_one')
    p['exclusion_reason']='included'
    checks=[('not_journal',~p.type.str.lower().eq('journal')),('missing_v2_percentile',p.running_var.isna()),('nonpositive_or_missing_world_volume',~p.world_documents.gt(0)),('thai_articles_exceed_world_documents',p.thai_articles.gt(p.world_documents))]
    for reason,bad in checks:p.loc[p.exclusion_reason.eq('included')&bad,'exclusion_reason']=reason
    coverage=p.groupby(['year','exclusion_reason']).agg(journal_years=('source_id','size'),thai_articles=('thai_articles','sum')).reset_index();coverage.to_csv(out/'coverage.csv',index=False)
    p[p.exclusion_reason.ne('included')].to_csv(out/'excluded_journal_years.csv.gz',index=False)
    p=p[p.exclusion_reason.eq('included')].copy().reset_index(drop=True)
    summaries=[];bins=[]
    for name,field,local in [('year',False,False),('year_area',True,False),('local_year',False,True),('local_year_area',True,True)]:
        ex,rates=expected_counts(p,field,local);p['expected_'+name]=ex;p['expected']=ex
        rates.to_csv(out/f'{name}_calibration.csv',index=False)
        summaries.append(summarise(p,name))
        for period,(start,end) in PERIODS.items():
            d=p[p.year.between(start,end)&p.expected.notna()].copy();d['bin']=np.minimum(np.floor(d.running_var),99).astype(int)
            g=d.groupby('bin')[['thai_articles','expected']].sum().reindex(range(100),fill_value=0).reset_index();g['benchmark']=name;g['period']=period;bins.append(g)
    p.drop(columns='expected').to_csv(out/'journal_year_expected_counts.csv.gz',index=False)
    result=pd.concat(summaries);result.to_csv(out/'window_comparisons.csv',index=False);bins=pd.concat(bins);bins.to_csv(out/'bin_comparisons.csv',index=False)
    fig,axes=plt.subplots(1,2,figsize=(11,4),sharey=True)
    for ax,name,title in zip(axes,['year','year_area'],['Adjusted by year','Adjusted by year and broad field']):
        d=bins[(bins.benchmark==name)&bins.period.eq('2016-2025')&bins.bin.between(60,89)]
        ax.bar(d.bin+.5,d.thai_articles,width=.85,color='.75',label='Observed Thai articles');ax.plot(d.bin+.5,d.expected,'k--',lw=1.4,label='Worldwide-volume benchmark');ax.axvline(75,color='black',lw=.8);ax.axvspan(75,80,color='.9',alpha=.4);ax.set_title(title);ax.set_xlabel('V2 reconstructed best-category percentile');ax.spines[['top','right']].set_visible(False)
    axes[0].set_ylabel('Pooled Thai article count');axes[0].legend(frameon=False,fontsize=8);fig.tight_layout();fig.savefig(out/'worldwide_volume_benchmark.pdf');fig.savefig(out/'worldwide_volume_benchmark.png',dpi=160);plt.close(fig)
    paths=[src,*[args.bundle/'raw_data'/f'scimagojr {yr}.csv' for yr in range(2016,2026)]]
    (out/'input_sha256.json').write_text(json.dumps({str(x.relative_to(args.bundle)):hashlib.sha256(x.read_bytes()).hexdigest() for x in paths},indent=2))
    if args.bootstrap:
        from journal_bootstrap import run_bootstrap
        run_bootstrap(p,out,reps=args.bootstrap,seed=args.seed)
    print(coverage.groupby('exclusion_reason')[['journal_years','thai_articles']].sum().to_string())
    print(result[result.lower.eq(75)&result.upper_exclusive.eq(80)].to_string(index=False))
if __name__=='__main__':main()
