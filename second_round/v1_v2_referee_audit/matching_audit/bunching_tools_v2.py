"""Descriptive publication bunching: shared, auditable preparation and estimation.
No network requests. Original CSVs are never overwritten.
"""
from pathlib import Path
import re, warnings
import numpy as np
import pandas as pd
from numpy.polynomial import Polynomial
import matplotlib.pyplot as plt

COUNTRIES = ('Thailand', 'Singapore', 'Malaysia')

def audit_inputs(data_dir, out):
    data_dir, out = Path(data_dir), Path(out); out.mkdir(parents=True, exist_ok=True)
    audits, frames, conflicts = [], [], []
    for country in COUNTRIES:
        path = data_dir / f'papers_{country.lower()}.csv'
        if not path.exists():
            audits.append({'country': country, 'status': 'FILE MISSING'})
            continue
        d = pd.read_csv(path, dtype=str).fillna('')
        required = ['scopus_paper_id', 'year', 'journal', 'issn', 'eissn', 'affil_country']
        if not set(required).issubset(d):
            raise ValueError(f'{path.name}: missing columns {set(required)-set(d)}')
        if (d.scopus_paper_id.str.strip() == '').any():
            raise ValueError(f'{country}: blank publication ID')
        if not d.affil_country.eq(country).all():
            raise ValueError(f'{country}: unexpected search-country labels')
        for pid, g in d[d.duplicated('scopus_paper_id', False)].groupby('scopus_paper_id'):
            # Subject codes can differ legitimately; all substantive record fields must agree.
            bad = [c for c in required if g[c].nunique() > 1]
            if bad: conflicts.append({'country': country, 'paper': pid, 'fields': ','.join(bad)})
        raw = len(d)
        if 'subject_code' in d:
            codes = d.groupby('scopus_paper_id').subject_code.agg(lambda x: ';'.join(sorted(set(x))))
        d = d.drop_duplicates('scopus_paper_id').copy()
        if 'subject_code' in d: d['retrieved_subject_codes'] = d.scopus_paper_id.map(codes)
        years = pd.to_numeric(d.year, errors='coerce')
        if years.isna().any() or (years % 1 != 0).any(): raise ValueError('Invalid publication years')
        d['year'] = years.astype(int)
        for c in ['issn', 'eissn']:
            d[c] = d[c].str.replace('-', '', regex=False).str.strip().str.upper()
        audits.append({'country': country, 'status': 'loaded', 'raw_rows': raw,
                       'unique_papers': len(d), 'duplicate_rows_removed': raw-len(d),
                       'missing_both_issns': int(((d.issn=='') & (d.eissn=='')).sum())})
        frames.append(d)
    pd.DataFrame(audits).to_csv(out/'input_audit.csv', index=False)
    pd.DataFrame(conflicts, columns=['country','paper','fields']).to_csv(out/'duplicate_conflicts.csv', index=False)
    if conflicts: raise ValueError('Conflicting duplicate metadata: inspect duplicate_conflicts.csv before proceeding')
    if not frames: raise FileNotFoundError('No papers_country.csv files found in DATA_DIR')
    d = pd.concat(frames, ignore_index=True)
    d.groupby(['affil_country','year']).size().rename('unique_papers').to_csv(out/'publication_year_counts.csv')
    return d, pd.DataFrame(audits)

RANKING_DEFINITIONS = ("quartile_labels", "all_scored_sources", "journal_only")
ANALYSIS_VERSION = "paper-primary-v4"


def load_rankings(data_dir, years, rank_universe="quartile_labels", journal_only=None):
    """Reconstruct percentiles by year. Official labels define primary eligibility.

    All modes return a matching pool with official Q1-Q4 labels. The alternatives
    change the ranking denominator, not the definition of an eligible outcome.
    """
    import gc
    if journal_only is not None:
        rank_universe = "journal_only" if journal_only else "all_scored_sources"
    if rank_universe not in RANKING_DEFINITIONS:
        raise ValueError(f"Unknown ranking definition: {rank_universe}")
    frames, category_frames = [], []
    for yr in sorted(set(years)):
        choices=[Path(data_dir)/f'scimago_{yr}.csv', Path(data_dir)/f'scimagojr {yr}.csv']
        paths=[p for p in choices if p.exists()]
        if not paths: raise FileNotFoundError(f'Missing SCImago {yr}: expected {choices[0].name} or {choices[1].name}')
        if len(paths)>1: raise ValueError(f'Two ranking files for {yr}; retain one unambiguous input name')
        r=pd.read_csv(paths[0],sep=';',dtype=str).fillna('')
        r.columns=[re.sub(r'\s+', '_', c.strip().lower()) for c in r.columns]
        required={'issn','sjr','categories','sjr_best_quartile'}
        if not required.issubset(r):raise ValueError(f'{paths[0].name}: missing required ranking columns')
        r['rank_year']=yr
        r['sjr_score']=pd.to_numeric(r.sjr.str.replace(',', '.', regex=False),errors='coerce')
        r['issns']=r.issn.apply(lambda v:sorted(set(re.findall(r'\b[0-9]{7}[0-9Xx]\b',v.replace('-','').upper()))))
        if 'sourceid' in r and 'source_id' not in r:r['source_id']=r.sourceid
        r['journal_id']=r.apply(lambda z:'source:'+z.get('source_id','').strip() if z.get('source_id','').strip()
            else 'issn:'+','.join(z.issns),axis=1)
        r=r[r.journal_id.ne('issn:')].copy()
        if r.duplicated('journal_id').any():raise ValueError(f'{yr}: repeated journal identities; resolve before ranking')
        for col in ['publisher','areas','title','type']:
            if col not in r:r[col]=''
        c=r[['rank_year','journal_id','sjr_score','categories','type']].copy()
        c['category_raw']=c.categories.str.split(';');c=c.explode('category_raw')
        c['category_q']=c.category_raw.str.extract(r'\((Q[1-4])\)\s*$')[0]
        c['category_list']=c.category_raw.str.replace(r'\s*\(Q[1-4]\)\s*$','',regex=True).str.strip()
        c=c[c.category_list.ne('')&c.sjr_score.notna()].copy()
        if rank_universe=='quartile_labels':c=c[c.category_q.notna()].copy()
        elif rank_universe=='journal_only':
            if r['type'].eq('').all():raise ValueError('Journal-only sensitivity requires source type metadata')
            c=c[c['type'].str.lower().eq('journal')].copy()
        group=c.groupby('category_list')
        for method in ['average','min','max']:
            c['pct_'+method]=group.sjr_score.rank(method=method,pct=True)*100
        best=c.groupby(['rank_year','journal_id'])[['pct_average','pct_min','pct_max']].max().reset_index()
        r=r.merge(best,on=['rank_year','journal_id'],how='left',validate='one_to_one')
        r=r[r.sjr_best_quartile.isin(['Q1','Q2','Q3','Q4'])&r.pct_average.notna()].copy()
        keep=['rank_year','journal_id','issns','publisher','areas','title','type','sjr_best_quartile',
              'sjr_score','pct_average','pct_min','pct_max']
        r=r[keep];r['rank_universe']=rank_universe
        frames.append(r)
        c=c[['rank_year','journal_id','category_list','category_q','sjr_score','pct_average','pct_min','pct_max']]
        category_frames.append(c)
        del best,group
        gc.collect()
    return pd.concat(frames,ignore_index=True),pd.concat(category_frames,ignore_index=True)


def _strict_match_rankings(papers, ranks, lag=0):
    records=[]
    for row in ranks.itertuples():
        for issn in row.issns: records.append((row.rank_year,issn,row.journal_id))
    lookup=pd.DataFrame(records,columns=['rank_year','match_issn','journal_id']).drop_duplicates()
    if lookup.duplicated(['rank_year','match_issn']).any():
        raise ValueError('An ISSN maps to multiple journals in the same year; resolve ambiguity before matching')
    idx=lookup.set_index(['rank_year','match_issn']).journal_id.to_dict()
    d=papers.copy(); d['rank_year']=d.year-lag
    a=[idx.get((y,i)) for y,i in zip(d.rank_year,d.issn)]
    b=[idx.get((y,i)) for y,i in zip(d.rank_year,d.eissn)]
    if any(x and y and x!=y for x,y in zip(a,b)):
        raise ValueError('Print and electronic ISSNs point to different journals')
    d['journal_id']=[x or y for x,y in zip(a,b)]
    cols=['rank_year','journal_id','pct_average','pct_min','pct_max','sjr_best_quartile','publisher','areas','title']
    d=d.merge(ranks[cols],on=['rank_year','journal_id'],how='left',validate='many_to_one')
    d['running_var']=d.pct_average
    d['reconstructed_q']=pd.cut(d.running_var,[-np.inf,25,50,75,np.inf],right=False,labels=['Q4','Q3','Q2','Q1']).astype('string')
    return d

def match_rankings(papers, ranks, lag=0, audit_out=None):
    OUT = Path(audit_out) if audit_out is not None else Path("outputs/matching")
    OUT.mkdir(parents=True, exist_ok=True)
    matching_audits = []
    cleaned = ranks.copy()
    affected_year = cleaned["rank_year"].eq(2021)
    cleaned.loc[affected_year, "issns"] = cleaned.loc[affected_year, "issns"].apply(
        lambda ids: [value for value in ids if value != "20971605"]
    )
    # Resolve conflicting print/electronic candidates only by a unique exact
    # recorded-title match (case and surrounding whitespace ignored).
    lookup = cleaned.explode("issns").dropna(subset=["issns"])
    lookup = lookup.drop_duplicates(["rank_year", "issns", "journal_id"])
    if lookup.duplicated(["rank_year", "issns"]).any():
        raise ValueError("Additional ambiguous ISSNs require inspection before matching.")
    ids = lookup.set_index(["rank_year", "issns"])["journal_id"].to_dict()
    titles = cleaned.set_index(["rank_year", "journal_id"])["title"].to_dict()
    work = papers.copy().reset_index(drop=True)
    conflict_rows = []
    def normal_title(value):
        return str(value).strip().casefold() if pd.notna(value) else ""
    for pos, row in enumerate(work.itertuples(index=False)):
        year = row.year - lag
        a, b = ids.get((year, row.issn)), ids.get((year, row.eissn))
        if a is None or b is None or a == b:
            continue
        title_a, title_b = titles.get((year, a), ""), titles.get((year, b), "")
        recorded = normal_title(row.journal)
        agrees_a = bool(recorded) and recorded == normal_title(title_a)
        agrees_b = bool(recorded) and recorded == normal_title(title_b)
        if agrees_a and not agrees_b:
            work.at[pos, "eissn"] = ""
            decision, chosen = "exact_title_print", a
        elif agrees_b and not agrees_a:
            work.at[pos, "issn"] = ""
            decision, chosen = "exact_title_electronic", b
        else:
            work.at[pos, "issn"] = ""
            work.at[pos, "eissn"] = ""
            decision, chosen = "unresolved_unmatched", None
        conflict_rows.append(dict(
            scopus_paper_id=row.scopus_paper_id, country=row.affil_country,
            publication_year=row.year, rank_year=year, match_lag=lag,
            journal=row.journal, issn=row.issn, eissn=row.eissn,
            print_candidate=a, electronic_candidate=b,
            print_title=title_a, electronic_title=title_b,
            decision=decision, chosen_journal_id=chosen))
    audit_columns = ["scopus_paper_id", "country", "publication_year", "rank_year",
                     "match_lag", "journal", "issn", "eissn", "print_candidate",
                     "electronic_candidate", "print_title", "electronic_title",
                     "decision", "chosen_journal_id"]
    conflict_audit = pd.DataFrame(conflict_rows, columns=audit_columns)
    conflict_audit.to_csv(OUT / f"issn_conflict_resolutions_lag{lag}.csv", index=False)
    if len(conflict_audit):
        print(f"ISSN conflict decisions, lag {lag}:")
        print(conflict_audit.groupby(["country", "decision"]).size().to_string())
    result = _strict_match_rankings(work, cleaned, lag=lag)
    # Preserve source identifiers in outputs; exclusions affect matching only.
    result["issn"] = papers["issn"].to_numpy()
    result["eissn"] = papers["eissn"].to_numpy()
    affected = (result["rank_year"].eq(2021) &
                (result["issn"].eq("20971605") | result["eissn"].eq("20971605")))
    details = result.loc[affected].copy()
    details["match_lag"] = lag
    details.to_csv(OUT / f"ambiguous_issn_affected_papers_lag{lag}.csv", index=False)
    for country in sorted(result["affil_country"].unique()):
        g = details[details["affil_country"].eq(country)]
        matching_audits.append(dict(
            country=country, match_lag=lag, rank_year=2021, excluded_issn="20971605",
            affected_papers=len(g), matched_by_other_issn=int(g.journal_id.notna().sum()),
            left_unmatched=int(g.journal_id.isna().sum()),
            matched_with_valid_rank=int(g.running_var.notna().sum())))
    impact_path = OUT / "ambiguous_issn_impact.csv"
    old = pd.read_csv(impact_path) if impact_path.exists() else pd.DataFrame()
    if len(old): old = old[old.match_lag.ne(lag)]
    pd.concat([old, pd.DataFrame(matching_audits)], ignore_index=True).to_csv(impact_path, index=False)
    return result


def prepare(data_dir, out, years, countries, require_lag=True, rank_universe="quartile_labels"):
    out=Path(out); papers,audit=audit_inputs(data_dir,out)
    import json, platform
    (out/'run_configuration.json').write_text(json.dumps({'analysis_years':list(years),'countries':list(countries),
        'require_lag':require_lag,'rank_universe':rank_universe,'analysis_version':ANALYSIS_VERSION,'python':platform.python_version(),'numpy':np.__version__,'pandas':pd.__version__},indent=2))
    missing=set(countries)-set(papers.affil_country)
    if missing: raise FileNotFoundError(f'Missing country files: {sorted(missing)}. Set COUNTRIES explicitly for a partial run.')
    papers=papers[papers.affil_country.isin(countries)&papers.year.isin(years)].copy()
    for country in countries:
        absent=set(years)-set(papers.loc[papers.affil_country.eq(country),'year'])
        if absent: raise ValueError(f'{country}: no records in requested years {sorted(absent)}')
    rank_years=set(years)|({y-1 for y in years} if require_lag else set())
    ranks,categories=load_rankings(data_dir,rank_years,rank_universe=rank_universe)
    d=match_rankings(papers,ranks,audit_out=out)
    d.assign(matched=d.running_var.notna()).groupby(['affil_country','year']).agg(
        total=('scopus_paper_id','size'),matched=('matched','sum')).assign(
        match_rate=lambda z:z.matched/z.total).to_csv(out/'matching_by_country_year.csv')
    valid=d[d.running_var.notna()&d.sjr_best_quartile.isin(['Q1','Q2','Q3','Q4'])].copy()
    valid['agree']=valid.reconstructed_q.eq(valid.sjr_best_quartile)
    valid.groupby(['affil_country','year']).agree.agg(['size','mean']).to_csv(out/'quartile_agreement.csv')
    near=valid[valid.running_var.between(70,80)]
    near.groupby(['affil_country','year']).agree.agg(['size','mean']).to_csv(out/'quartile_agreement_near_q1.csv')
    pd.crosstab(valid.reconstructed_q,valid.sjr_best_quartile).to_csv(out/'quartile_confusion.csv')
    valid.loc[~valid.agree,['affil_country','year','journal_id','running_var','reconstructed_q','sjr_best_quartile']].drop_duplicates().to_csv(out/'quartile_disagreements.csv',index=False)
    if len(valid) and not valid.agree.all():
        warnings.warn('Reconstructed percentiles do not exactly reproduce official quartiles. Inspect near-Q1 disagreements before interpretation.')
    return d,ranks,categories,papers

def specification(cutoff=75, width=5, fit=(60,90), degree=4, bin_width=1, extra_exclude=(), measure_width=None):
    """width excludes +/-width from fitting; measure_width only changes excess measurement.
    None preserves the original specification exactly. Measurement stays inside the exclusion.
    """
    return dict(cutoff=cutoff,width=width,fit=fit,degree=degree,bin_width=bin_width,
                extra_exclude=extra_exclude,measure_width=measure_width)

def design(spec):
    cutoff,width,fit,p,bw=[spec[k] for k in ['cutoff','width','fit','degree','bin_width']]
    edges=np.arange(0,100+bw/2,bw); centers=(edges[:-1]+edges[1:])/2
    if not np.isclose(edges[-1],100): raise ValueError('Bin width must divide 100')
    if not all(np.any(np.isclose(edges,v)) for v in [cutoff,cutoff-width,cutoff+width]):
        raise ValueError('Threshold and exclusion edges must align with bin edges')
    if not (fit[0]<cutoff-width<cutoff+width<fit[1]): raise ValueError('Fit must extend beyond both exclusion boundaries')
    fitmask=(centers>=fit[0])&(centers<=fit[1])&~((centers>=cutoff-width)&(centers<cutoff+width))
    for lo,hi in spec.get('extra_exclude',()): fitmask&=~((centers>=lo)&(centers<hi))
    if fitmask.sum()<p+4: raise ValueError('Too few fitting bins for this polynomial (require at least degree+4)')
    mw=spec.get('measure_width')
    mw=width if mw is None else mw
    if not 0<mw<=width or not np.any(np.isclose(edges,cutoff+mw)):
        raise ValueError('Measurement width must align with bins and lie inside the excluded region')
    window=(centers>=cutoff)&(centers<cutoff+mw)
    return edges,centers,fitmask,window

def fit_counts(counts,spec):
    edges,centers,mask,win=design(spec)
    counts=np.asarray(counts,float)
    if counts.sum()==0: raise ValueError('Empty sample')
    if (counts[mask]>0).sum()<spec['degree']+2: raise ValueError('Too few occupied fitting bins')
    # Scaled polynomial fit has the same polynomial space as np.polyfit, with better conditioning.
    model=Polynomial.fit(centers[mask],counts[mask],spec['degree'])
    cf=model(centers); local=(centers>=spec['fit'][0])&(centers<=spec['fit'][1])
    if (cf[local]<=0).any(): raise ValueError('Nonpositive counterfactual counts inside fitting range')
    expected=cf[win].sum(); observed=counts[win].sum(); B=observed-expected
    return dict(b=B/cf[win].mean(),B=B,observed_window=observed,expected_window=expected,
                excess_pct_expected=100*B/expected,
                excess_pct_observed=100*B/observed if observed else np.nan,
                b_percentile_units=spec['bin_width']*B/cf[win].mean(),
                counts=counts,counterfactual=cf,centers=centers,n=counts.sum())

METRICS=['b','B','excess_pct_expected','excess_pct_observed','b_percentile_units']

def point(d,spec):
    x=pd.to_numeric(d.running_var,errors='coerce').dropna().to_numpy()
    if ((x<0)|(x>100)).any(): raise ValueError('Percentiles outside [0,100]')
    return fit_counts(np.histogram(x,bins=design(spec)[0])[0],spec)

def estimate(d,spec=None,reps=500,mode='paper',seed=42):
    spec=spec or specification(); d=d[d.running_var.notna()].copy()
    try: res=point(d,spec)
    except ValueError as e: return {'status':'invalid: '+str(e),'n':len(d)}
    out={k:res[k] for k in METRICS+['observed_window','expected_window','n']}
    out.update(status='ok',journals=d.journal_id.nunique(),bootstrap=mode,reps_requested=reps)
    if not reps:return out
    rng=np.random.default_rng(seed); samples=[]
    edges=design(spec)[0]; counts=res['counts']; nb=len(counts)
    if mode=='journal':
        if d.journal_id.isna().any(): raise ValueError('Cluster inference requires journal IDs')
        codes,ids=pd.factorize(d.journal_id); bins=np.minimum(np.searchsorted(edges,d.running_var,side='right')-1,nb-1)
        mat=np.zeros((len(ids),nb)); np.add.at(mat,(codes,bins),1)
        if len(ids)<2: return dict(out,status='invalid: fewer than two journals')
    for _ in range(reps):
        if mode=='journal': simulated=rng.multinomial(len(ids),np.full(len(ids),1/len(ids)))@mat
        elif mode=='paper': simulated=rng.multinomial(int(counts.sum()),counts/counts.sum())
        else: raise ValueError('mode must be journal or paper')
        try:
            fit_result=fit_counts(simulated,spec)
            samples.append([fit_result[k] for k in METRICS])
        except ValueError: pass
    out['reps_valid']=len(samples); out['invalid_fraction']=1-len(samples)/reps
    if len(samples)<max(2,.9*reps): out['status']='unstable bootstrap; intervals suppressed'; return out
    arr=np.asarray(samples)
    for i,k in enumerate(METRICS):
        out[k+'_se']=arr[:,i].std(ddof=1)
        out[k+'_lo'],out[k+'_hi']=np.quantile(arr[:,i],[.025,.975])
    return out

def _histogram_drawer(groups, spec, mode, rng):
    """Joint draws; shared papers retain one multiplicity in every group.

    Paper draws condition on group membership counts. Within each membership
    stratum, sample unique papers with replacement. Compress identical bin vectors
    for efficiency; this is exactly equivalent to sampling individual paper IDs.
    """
    edges=design(spec)[0]; nb=len(edges)-1
    if mode=='paper' and len(groups)==1:
        counts=np.histogram(groups[0].running_var,bins=edges)[0]
        return lambda: [rng.multinomial(int(counts.sum()),counts/counts.sum())]
    if mode=='paper':
        series=[]
        for i,g in enumerate(groups):
            if 'scopus_paper_id' not in g or g.scopus_paper_id.isna().any() or g.scopus_paper_id.astype(str).str.strip().eq('').any():
                raise ValueError('Joint paper bootstrap requires nonmissing Scopus paper IDs')
            if g.scopus_paper_id.duplicated().any():
                raise ValueError('Each comparison group must contain unique paper IDs')
            bins=np.minimum(np.searchsorted(edges,g.running_var,side='right')-1,nb-1)
            series.append(pd.Series(bins,index=g.scopus_paper_id.astype(str),name=i))
        vectors=pd.concat(series,axis=1).fillna(-1).astype(int).to_numpy()
        patterns,inverse=np.unique(vectors>=0,axis=0,return_inverse=True)
        strata=[]
        for k,pattern in enumerate(patterns):
            cells,counts=np.unique(vectors[inverse==k],axis=0,return_counts=True)
            strata.append((np.flatnonzero(pattern),cells,counts))
        def draw():
            result=[np.zeros(nb) for _ in groups]
            for members,cells,counts in strata:
                multiplicity=rng.multinomial(int(counts.sum()),counts/counts.sum())
                for i in members:
                    result[i]+=np.bincount(cells[:,i],weights=multiplicity,minlength=nb)
            return result
        return draw
    if mode!='journal': raise ValueError('mode must be paper or journal')
    if any(g.journal_id.isna().any() for g in groups): raise ValueError('Missing journal ID')
    ids=list(pd.unique(groups[0].journal_id)) if len(groups)==1 else sorted(set().union(*(set(g.journal_id) for g in groups)))
    if len(ids)<2: raise ValueError('fewer than two journals')
    idx={j:i for i,j in enumerate(ids)}; cells=[]
    for g in groups:
        bins=np.minimum(np.searchsorted(edges,g.running_var,side='right')-1,nb-1)
        t=pd.DataFrame({'j':g.journal_id.map(idx).to_numpy(),'bin':bins}).value_counts().reset_index(name='count')
        cells.append((t.j.to_numpy(),t['bin'].to_numpy(),t['count'].to_numpy()))
    def draw():
        m=rng.multinomial(len(ids),np.full(len(ids),1/len(ids)))
        return [np.bincount(b,weights=m[j]*n,minlength=nb) for j,b,n in cells]
    return draw

def contrast(groups,weights,spec=None,reps=500,seed=42,mode='paper'):
    """Paper-primary contrast; journal mode is supplementary robustness."""
    if not groups or len(groups)!=len(weights): raise ValueError('Groups and weights must agree')
    spec=spec or specification(); groups=[g[g.running_var.notna()].copy() for g in groups]
    try: fits=[point(g,spec) for g in groups]
    except ValueError as e:return {'status':'invalid: '+str(e)}
    out={'status':'ok','bootstrap':'joint '+mode,'reps_requested':reps}
    for k in METRICS:out[k]=sum(w*f[k] for w,f in zip(weights,fits))
    if not reps:return out
    draw=_histogram_drawer(groups,spec,mode,np.random.default_rng(seed)); draws=[]
    for _ in range(reps):
        try:
            fs=[fit_counts(c,spec) for c in draw()]
            draws.append([sum(w*f[k] for w,f in zip(weights,fs)) for k in METRICS])
        except ValueError:pass
    out.update(reps_valid=len(draws),invalid_fraction=1-len(draws)/reps)
    if len(draws)>=max(2,.9*reps):
        a=np.asarray(draws)
        for i,k in enumerate(METRICS):
            out[k+'_se']=a[:,i].std(ddof=1);out[k+'_lo'],out[k+'_hi']=np.quantile(a[:,i],[.025,.975])
    else:out['status']='unstable bootstrap; intervals suppressed'
    return out

def subset(d,country,years):return d[d.affil_country.eq(country)&d.year.isin(years)&d.running_var.notna()].copy()

def run_groups(d,countries,periods,spec=None,reps=500,mode='paper'):
    return pd.DataFrame([dict(country=c,period=p,**estimate(subset(d,c,ys),spec,reps,mode))
                         for c in countries for p,ys in periods.items()])

def save(table,out,name):
    Path(out).mkdir(parents=True,exist_ok=True);table.to_csv(Path(out)/(name+'.csv'),index=False)
    return table

def panels(d,countries,periods,out,name,spec=None):
    spec=spec or specification(); fig,axes=plt.subplots(len(countries),len(periods),squeeze=False,
          figsize=(5*len(periods),3.8*len(countries)))
    for i,c in enumerate(countries):
        for j,(label,ys) in enumerate(periods.items()):
            ax=axes[i,j]; g=subset(d,c,ys)
            ax.set_title(f'{chr(65+i*len(periods)+j)}. {c}, {label}')
            try:
                r=point(g,spec); x=r['centers']; m=(x>=spec['fit'][0])&(x<=spec['fit'][1])
                ax.bar(x[m],r['counts'][m],width=spec['bin_width'],alpha=.5,label='Observed')
                ax.plot(x[m],r['counterfactual'][m],'k--',label='Smooth fitted benchmark')
                ax.axvspan(spec['cutoff'],spec['cutoff']+spec['width'],alpha=.15,color='orange',label='Excess-mass window')
                ax.axvline(spec['cutoff'],color='black',lw=.8)
                ax.set_xlabel('Reconstructed best-category percentile');ax.set_ylabel('Publications')
            except ValueError as e: ax.text(.05,.5,str(e),transform=ax.transAxes,wrap=True)
    axes[0,0].legend(fontsize=8);fig.tight_layout();fig.savefig(Path(out)/(name+'.pdf'));plt.show();plt.close(fig)

def annual_plot(t,out,name):
    fig,ax=plt.subplots(figsize=(9,5))
    if 'excess_pct_expected' in t:
        for c,g in t.groupby('country'):
            g=g.sort_values('year');ax.plot(g.year,g.excess_pct_expected,'o-',label=c)
            if {'excess_pct_expected_lo','excess_pct_expected_hi'}.issubset(g):
                ax.fill_between(g.year,g.excess_pct_expected_lo,g.excess_pct_expected_hi,alpha=.15)
    ax.axhline(0,color='grey',lw=.8);ax.set(xlabel='Publication year',ylabel='Excess as % of fitted window count')
    ax.legend();fig.tight_layout();fig.savefig(Path(out)/(name+'.pdf'));plt.show();plt.close(fig)

def resolve_ranking_filenames(data_dir, out, years):
    DATA_DIR, OUT = Path(data_dir), Path(out)
    OUT.mkdir(parents=True, exist_ok=True)
    ANALYSIS_YEARS = list(years)
    import hashlib
    import shutil
    from datetime import datetime
    
    rank_years = sorted(set(ANALYSIS_YEARS) | {y - 1 for y in ANALYSIS_YEARS})
    backup_dir = OUT / "input_backups" / datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    selection = []
    for year in rank_years:
        old = DATA_DIR / f"scimago_{year}.csv"
        preferred = DATA_DIR / f"scimagojr {year}.csv"
        if old.is_file() and preferred.is_file():
            old_hash = hashlib.sha256(old.read_bytes()).hexdigest()
            chosen_hash = hashlib.sha256(preferred.read_bytes()).hexdigest()
            backup_dir.mkdir(parents=True, exist_ok=True)
            destination = backup_dir / old.name
            shutil.move(str(old), str(destination))
            selection.append(dict(year=year, kept=str(preferred), backup=str(destination),
                                  identical=old_hash == chosen_hash,
                                  backup_sha256=old_hash, kept_sha256=chosen_hash))
            print(f"Kept {preferred.name}; backed up {old.name}; identical={old_hash == chosen_hash}")
    if selection:
        log = OUT / "ranking_file_selection.csv"
        previous = pd.read_csv(log) if log.exists() else pd.DataFrame()
        pd.concat([previous, pd.DataFrame(selection)], ignore_index=True).to_csv(log, index=False)
    else:
        print("No duplicate ranking filenames found.")
    


# Original supplied estimator retained solely for reconciliation.
def legacy_bunching_estimator(data, cutoff=75, exclude_width=5,
                       poly_order=4, bin_width=1,
                       n_boot=500, rng_seed=42, fit_range=(60,90)):
    """
    Chetty et al. (2011)-style bunching estimator.

    Running variable:
        Official SCImago best-category percentile.

    Main specification:
        Fourth-order polynomial fitted within a local window around the cutoff,
        excluding the threshold region.
    """

    rng = np.random.default_rng(rng_seed)

    x = np.asarray(data, dtype=float)
    x = x[np.isfinite(x)]

    bins = np.arange(0, 100 + bin_width, bin_width)
    cents = bins[:-1] + bin_width / 2

    if fit_range is None:
        fit_low, fit_high = 0, 100
    else:
        fit_low, fit_high = fit_range

    def _fit(sample):

        counts, _ = np.histogram(sample, bins=bins)

        in_fit_range = (cents >= fit_low) & (cents <= fit_high)

        # Exclude threshold region on both sides of cutoff when fitting
        # the counterfactual. Excess mass is then measured just above cutoff.
        excluded_for_fit = (
            (cents >= cutoff - exclude_width) &
            (cents <  cutoff + exclude_width)
        )

        fit_mask = in_fit_range & (~excluded_for_fit)

        if fit_mask.sum() <= poly_order + 1:
            raise ValueError("Not enough bins to fit polynomial. Widen fit_range or lower poly_order.")

        coeffs = np.polyfit(cents[fit_mask], counts[fit_mask].astype(float), poly_order)
        cf = np.polyval(coeffs, cents)

        bmask = (
            (cents >= cutoff) &
            (cents < cutoff + exclude_width)
        )

        B = (counts[bmask] - cf[bmask]).sum()
        avg_cf = cf[bmask].mean()
        b = B / avg_cf if avg_cf > 0 else np.nan

        return b, B, counts, cf

    b_hat, B_hat, counts_obs, cf_obs = _fit(x)

    if n_boot and n_boot > 0 and len(x) > 1:
        b_boot = []
        for _ in range(n_boot):
            sample = rng.choice(x, size=len(x), replace=True)
            try:
                b_boot.append(_fit(sample)[0])
            except Exception:
                b_boot.append(np.nan)
        b_se = np.nanstd(b_boot, ddof=1)
    else:
        b_se = np.nan

    return {
        "b": b_hat,
        "B": B_hat,
        "b_se": b_se,
        "counts": counts_obs,
        "counterfactual": cf_obs,
        "bins": cents,
        "cutoff": cutoff,
        "n": len(x),
        "poly_order": poly_order,
        "exclude_width": exclude_width,
        "fit_range": fit_range
    }


def _legacy_rank_map(data_dir, years, journal_only=False):
    """Original ranking logic, processed one year at a time to limit peak memory."""
    import gc
    lookup = {}
    wanted = {'issn', 'sjr', 'categories', 'type'}
    for year in sorted(years):
        print(f"  Reconciliation ranking year {year}; journal_only={journal_only}", flush=True)
        candidates=[Path(data_dir)/f'scimagojr {year}.csv',Path(data_dir)/f'scimago_{year}.csv']
        path=next((p for p in candidates if p.is_file()),None)
        if path is None: raise FileNotFoundError(f'Reconciliation requires ranking year {year}')
        r=pd.read_csv(path,sep=';',dtype=str,encoding='utf-8-sig',
                      usecols=lambda c:c.strip().lower().replace(' ','_') in wanted)
        r.columns=[c.strip().lower().replace(' ','_') for c in r.columns]
        if journal_only and 'type' in r:r=r[r['type'].str.lower().eq('journal')].copy()
        r['sjr_score']=pd.to_numeric(r.sjr.str.replace(',','.',regex=False),errors='coerce')
        r['category_list']=r.categories.fillna('').apply(lambda value:[
            re.sub(r'\s*\(Q\d\)\s*$','',part).strip()
            for part in value.split(';') if part.strip()])
        r=r[['issn','sjr_score','category_list']].explode('category_list')
        r=r[r.category_list.notna() & r.category_list.ne('')].copy()
        r['pct']=r.groupby('category_list').sjr_score.rank(pct=True)*100
        r['issn_both']=r.issn.fillna('').str.split(',')
        r=r[['issn_both','category_list','pct']].explode('issn_both')
        r['issn_both']=r.issn_both.str.replace('-','',regex=False).str.strip()
        r=r.dropna()
        r=r[r.issn_both.ne('')].drop_duplicates(['issn_both','category_list'])
        best=r.groupby('issn_both').pct.max()
        lookup.update(((issn,int(year)),value) for issn,value in best.items())
        del r,best
        gc.collect()
    return lookup


def reconcile_original(data_dir,out,years,countries,periods,revised,reps=500):
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    import gc
    needed=['scopus_paper_id','affil_country','year','issn','eissn']
    frames=[]
    for c in countries:
        g=pd.read_csv(Path(data_dir)/f'papers_{c.lower()}.csv',dtype=str,usecols=needed)
        g['year']=pd.to_numeric(g.year,errors='coerce')
        for k in ['issn','eissn']:g[k]=g[k].fillna('').str.strip()
        frames.append(g[g.year.isin(years)])
    raw=pd.concat(frames,ignore_index=True)
    del frames,g
    dedup=raw.drop_duplicates(['affil_country','scopus_paper_id']).copy()
    old_years=sorted(set(years)&set(range(2015,2025)))
    if not old_years:raise ValueError('No overlap with original loader years 2015–2024')
    def matched(frame,lookup):
        g=frame.copy()
        g['running_var']=[lookup.get((a,int(y)),lookup.get((b,int(y)),np.nan))
                          for a,b,y in zip(g.issn,g.eissn,g.year)]
        return g
    rows=[];coverage=[];lookup={}
    stages=['0_original_code','1_deduplicate','2_requested_ranking_years',
            '3_journal_only_universe','4_primary_definition_and_matching']
    for stage in stages:
        print(f"Reconciliation stage: {stage}",flush=True)
        if stage in ['0_original_code','2_requested_ranking_years','3_journal_only_universe']:
            lookup.clear()
            gc.collect()
            lookup=_legacy_rank_map(data_dir,old_years if stage=='0_original_code' else years,
                                    journal_only=stage=='3_journal_only_universe')
        if stage=='4_primary_definition_and_matching':
            lookup.clear();gc.collect()
            frame=revised[['affil_country','year','running_var']]
        else:
            frame=matched(raw if stage=='0_original_code' else dedup,lookup)
        coverage.append(frame.assign(matched=frame.running_var.notna()).groupby(['affil_country','year']).agg(
            rows=('running_var','size'),matched=('matched','sum')).reset_index().assign(stage=stage))
        for c in countries:
            for label,ys in periods.items():
                x=frame.loc[frame.affil_country.eq(c)&frame.year.isin(ys),'running_var'].dropna().to_numpy()
                if len(x)==0:
                    rows.append(dict(stage=stage,country=c,period=label,status='empty',n=0));continue
                res=legacy_bunching_estimator(x,n_boot=reps if stage=='0_original_code' else 0)
                rows.append(dict(stage=stage,country=c,period=label,n=len(x),status='original estimator',
                                 b=res['b'],B=res['B'],b_se=res['b_se'],excess_pct_expected=20*res['b']))
        # Persist completed stages, so a later interruption does not lose the benchmark.
        save(pd.DataFrame(rows),out,'original_to_revised_bridge_partial')
        save(pd.concat(coverage,ignore_index=True),out,'bridge_sample_coverage_partial')
        del frame
        gc.collect()
    del raw,dedup,lookup
    gc.collect()
    for c in countries:
        for label,ys in periods.items():
            rows.append(dict(stage='5_revised_fit_guards',country=c,period=label,
                             **estimate(subset(revised,c,ys),reps=0)))
    tab=pd.DataFrame(rows)
    tab['delta_b_from_previous']=tab.groupby(['country','period']).b.diff()
    save(tab,out,'original_to_revised_bridge')
    save(pd.concat(coverage,ignore_index=True),out,'bridge_sample_coverage')
    # Values transcribed from the supplied manuscript; rounded printed numbers are comparison targets, not results.
    refs=[('Thailand','2016-2025',.626,.103),('Thailand','2016-2019',-.138,.176),
          ('Thailand','2020-2025',.924,.125),('Singapore','2016-2019',-.496,.174),
          ('Singapore','2020-2025',-.531,.108),('Malaysia','2016-2019',-.806,.113),
          ('Malaysia','2020-2025',.977,.119)]
    ref=pd.DataFrame(refs,columns=['country','period','manuscript_b','manuscript_b_se'])
    baseline=tab[tab.stage.eq('0_original_code')]
    comparison=ref.merge(baseline,on=['country','period'],how='left')
    comparison['difference_from_printed_b']=comparison.b-comparison.manuscript_b
    comparison['agrees_to_printed_3dp']=comparison.b.round(3).eq(comparison.manuscript_b)
    save(comparison,out,'manuscript_numeric_reconciliation')
    return tab


def manuscript_exhibits(d,ranks,years,countries,periods,output_root,spec):
    """Produce retained exhibits and named supplementary diagnostics from computed results."""
    import shutil
    output_root=Path(output_root);out=output_root/'manuscript';out.mkdir(parents=True,exist_ok=True)
    main=output_root/'main';timing=output_root/'timing';composition=output_root/'composition'
    manifest=[];captions=[]
    def register(name,original,placement,caption,status='produced'):
        manifest.append(dict(output=name,original=original,placement=placement,status=status))
        captions.append(f'## {name}\n{caption}\n')
    def finish(fig,name,original,placement,caption):
        fig.tight_layout();fig.savefig(out/(name+'.pdf'),bbox_inches='tight')
        import io
        buffer=io.BytesIO()
        fig.savefig(buffer,format='png',dpi=200,bbox_inches='tight')
        (out/(name+'.png')).write_bytes(buffer.getvalue());plt.close(fig)
        register(name,original,placement,caption)
    def read(path):
        if not path.exists() or path.stat().st_size<2:return pd.DataFrame()
        try:return pd.read_csv(path)
        except pd.errors.EmptyDataError:return pd.DataFrame()
    def density(name,groups,cutoff=75,fit=(60,90),original='',placement='main'):
        if not groups:
            register(name,original,placement,'Requested sample unavailable.','skipped: sample unavailable');return
        cols=min(2,len(groups));nr=int(np.ceil(len(groups)/cols))
        fig,axes=plt.subplots(nr,cols,figsize=(6*cols,4*nr),squeeze=False)
        data=[];local_spec=specification(cutoff=cutoff,fit=fit)
        for i,(label,g) in enumerate(groups):
            ax=axes.flat[i];ax.set_title(f'{chr(65+i)}. {label}',fontsize=10)
            try:
                z=point(g,local_spec);x=z['centers'];m=(x>=fit[0])&(x<=fit[1])
                ax.bar(x[m],z['counts'][m],width=1,color='#507da5',alpha=.6,label='Observed')
                ax.plot(x[m],z['counterfactual'][m],'k--',label='Fitted smooth benchmark')
                ax.axvspan(cutoff,cutoff+5,color='#edaa42',alpha=.25,label='Excess-mass window')
                ax.axvline(cutoff,color='black',lw=.8)
                ax.text(.03,.95,f"b = {z['b']:.3f}; excess = {z['excess_pct_expected']:.1f}%",transform=ax.transAxes,va='top',fontsize=9)
                ymax=max(z['counts'][m].max(),z['counterfactual'][m].max());ax.set_ylim(0,ymax*1.25)
                data.extend(dict(panel=label,percentile=xv,observed=nv,fitted=cv) for xv,nv,cv in zip(x[m],z['counts'][m],z['counterfactual'][m]))
            except ValueError as e:ax.text(.05,.5,'Invalid fit: '+str(e),transform=ax.transAxes,wrap=True)
            ax.set(xlim=fit,xlabel='Reconstructed best-category percentile',ylabel='Publications')
        for ax in list(axes.flat)[len(groups):]:ax.set_visible(False)
        h,l=axes.flat[0].get_legend_handles_labels()
        if h:axes.flat[0].legend(fontsize=8,loc='upper right')
        pd.DataFrame(data).to_csv(out/(name+'_data.csv'),index=False)
        finish(fig,name,original,placement,f"Panels: {'; '.join(label for label,_ in groups)}. One-percentile bins; fourth-degree polynomial fitted over {fit[0]}–{fit[1]}, excluding {cutoff-5}–{cutoff+5}. Orange shading marks the {cutoff}–{cutoff+5} excess-mass window. Signed excess is relative to the smooth fitted benchmark. Rankings are reconstructed, not official percentile observations. No causal interpretation.")
    def coefficient(name,table,label,metric,original='',placement='supplement'):
        if table.empty or metric not in table or not pd.to_numeric(table[metric],errors='coerce').notna().any():
            register(name,original,placement,'No valid estimates available.','skipped: no valid estimates');return
        t=table.copy();t[label]=t[label].astype(str)
        fig,ax=plt.subplots(figsize=(10,max(3.5,.32*len(t)+1)))
        for i,row in enumerate(t.to_dict('records')):
            value=row.get(metric,np.nan)
            if pd.isna(value):continue
            ax.plot(value,i,'o',color='#285d89')
            lo,hi=row.get(metric+'_lo',np.nan),row.get(metric+'_hi',np.nan)
            if pd.notna(lo) and pd.notna(hi):ax.plot([lo,hi],[i,i],color='#285d89')
        ax.set_yticks(range(len(t)),t[label]);ax.invert_yaxis();ax.axvline(0,color='grey',lw=.7)
        ax.set_xlabel('Excess as % of fitted window count' if metric=='excess_pct_expected' else 'Bin-normalised bunching coefficient b')
        t.to_csv(out/(name+'_data.csv'),index=False)
        finish(fig,name,original,placement,'Points show descriptive estimates; horizontal lines, where available, show 95% paper-bootstrap percentile intervals. Missing intervals indicate point-only diagnostics or suppressed unstable intervals; inspect the accompanying data and status columns.')
    pooled={f'{min(years)}-{max(years)}':list(years)}
    split={k:v for k,v in periods.items() if len(v)<len(years)}
    # Figure 1: conceptual only, not estimated reward magnitudes or historical treatment.
    fig,ax=plt.subplots(figsize=(7,4));ax.step([0,25,50,75,100],[1,2,3,4,4],where='post',lw=2)
    for x in [25,50,75]:ax.axvline(x,ls=':',color='grey',lw=.7)
    ax.set(xlabel='Illustrative journal percentile',ylabel='Illustrative reward tier (arbitrary units)',ylim=(0,4.7))
    ax.set_title('Illustrative quartile-based schedule')
    finish(fig,'fig01_conceptual_reward_tiers','Figure 1','optional background/supplement','Stylised reward tiers in arbitrary units. This is not an observed university schedule, historical exposure measure, or evidence about welfare. Actual institutional examples require separately verified documentary citations.')
    if 'Thailand' in countries:
        density('fig02_thailand_pooled',[(k,subset(d,'Thailand',v)) for k,v in pooled.items()],original='Figure 2')
        density('fig03_thailand_periods',[(k,subset(d,'Thailand',v)) for k,v in split.items()],original='Figure 3',placement='supplement; overlaps Figure 4')
    groups=[(c+', '+k,subset(d,c,v)) for c in ['Thailand','Singapore'] if c in countries for k,v in split.items()]
    density('fig04_thailand_singapore',groups,original='Figure 4')
    changes=read(main/'descriptive_changes.csv')
    coefficient('fig05_descriptive_changes',changes,'comparison','b','Figure 5','main')
    if 'Thailand' in countries:
        th=subset(d,'Thailand',years)
        groups=[('SOCI / ECON / BUSI / PSYC',th[th.subject_code.isin(['SOCI','ECON','BUSI','PSYC'])]),
                ('MEDI / PHYS / ENGI / CHEM',th[th.subject_code.isin(['MEDI','PHYS','ENGI','CHEM'])])] if 'subject_code' in th else []
        density('fig06_original_field_groups',groups,original='Figure 6',placement='supplement')
        density('fig08_thailand_q2',[(k,subset(d,'Thailand',v)) for k,v in periods.items()],cutoff=50,fit=(35,65),original='Figure 8',placement='supplement')
    if 'Malaysia' in countries:density('fig09_malaysia',[(k,subset(d,'Malaysia',v)) for k,v in split.items()],original='Figure 9',placement='supplement; exploratory capped sample')
    upper=read(main/'upper_tail_concentration.csv');upper=upper[upper.period.isin(split)] if len(upper) else upper
    if len(upper):
        pivot=upper.pivot(index='country',columns='period',values='top5_share_of_q1_pct').reindex(countries)
        fig,ax=plt.subplots(figsize=(8,4));pivot.plot.bar(ax=ax,rot=0)
        ax.set(xlabel='',ylabel='Share of Q1 publications at percentile ≥95 (%)')
        finish(fig,'fig07_upper_tail','Figure 7','main or supplement','Share of officially Q1 publications at reconstructed percentile ≥95. The numerator is the top 5% of the full percentile scale, not the top 5% within Q1. Periods are descriptive; Malaysia is exploratory. No inferential intervals are attached.')
        upper.to_csv(out/'fig07_upper_tail_data.csv',index=False)
    fig,axes=plt.subplots(1,len(countries),figsize=(5*len(countries),4),squeeze=False)
    hist=[]
    for i,c in enumerate(countries):
        x=subset(d,c,years).running_var;counts,edges=np.histogram(x,bins=np.arange(101));pct=100*counts/max(1,counts.sum())
        ax=axes.flat[i];ax.bar(edges[:-1]+.5,pct,width=1)
        for v in [25,50,75]:ax.axvline(v,color='black',ls='--',lw=.7)
        ax.set(title=f'{chr(65+i)}. {c}',xlabel='Reconstructed percentile',ylabel='Share of matched papers (%)')
        hist.extend(dict(country=c,bin_start=j,percent=v) for j,v in enumerate(pct))
    finish(fig,'figA01_running_variable','Figure A1','supplement','Full distribution of reconstructed best-category percentiles, weighted by publications. Vertical lines mark 25, 50 and 75. Best-category maximisation means the ranking distribution need not be uniform.')
    pd.DataFrame(hist).to_csv(out/'figA01_running_variable_data.csv',index=False)
    grid=read(timing/'specification_grid_change_differences.csv')
    if len(grid):
        g=grid[grid.family.eq('polynomial_window')];fig,ax=plt.subplots(figsize=(8,4))
        for fit,h in g.groupby('fit'):ax.plot(h.degree,h.b_change_difference,'o-',label=fit)
        ax.axvline(4,color='grey',ls=':');ax.axhline(0,color='grey',lw=.8)
        ax.set(xlabel='Polynomial degree',ylabel='Thailand change minus Singapore change (b)');ax.legend(title='Fitting range')
        finish(fig,'figA02_specification_grid','Figure A2','supplement','Point estimates of the descriptive difference in changes across the complete polynomial/window grid. No confidence intervals. Invalid specifications remain missing in the plot and are retained with status in specification_grid.csv; degree 4 and range 60–90 are the main specification.')
        g.to_csv(out/'figA02_specification_grid_data.csv',index=False)
    lag=read(timing/'annual_lagged_common_sample.csv')
    if len(lag):
        fig,axes=plt.subplots(len(countries),1,figsize=(9,3.5*len(countries)),squeeze=False)
        for i,c in enumerate(countries):
            ax=axes.flat[i]
            for label,g in lag[lag.country.eq(c)].groupby('rank_measure'):
                g=g.sort_values('year');ax.plot(g.year,g.excess_pct_expected, 'o--' if label=='previous_year' else 's-', label=label.replace('_',' '))
                if {'excess_pct_expected_lo','excess_pct_expected_hi'}.issubset(g):ax.fill_between(g.year,g.excess_pct_expected_lo,g.excess_pct_expected_hi,alpha=.12)
            ax.axhline(0,color='grey',lw=.7);ax.set(title=f'{chr(65+i)}. {c}',xlabel='Publication year',ylabel='Excess over fitted count (%)');ax.legend()
        finish(fig,'figA03_annual_rank_timing','Figure A3','main annual-profile candidate / supplement','Same-year versus previous-year rankings on papers matched under both definitions. Shading, where available, gives 95% paper-bootstrap intervals. This addresses rank-information timing, not submission dates or policy exposure. All countries are shown; the original figure showed Thailand.')
        lag.to_csv(out/'figA03_annual_rank_timing_data.csv',index=False)
    # Additional referee-facing figures use saved results, without rerunning estimators.
    for name,path,labelparts,original in [
        ('figA04_placebos',timing/'placebo_cutoffs.csv',['country','period','cutoff'],'new: R1 smoothness/placebos'),
        ('figA05_journal_exclusions',composition/'journal_exclusions.csv',['country','period','exclusion'],'new: journal influence'),
        ('figA07_publishers',composition/'publisher_exclusions.csv',['country','period','restriction'],'new: R1 publisher expansion'),
        ('figA08_field_standardisation',composition/'common_field_composition_point_estimates.csv',['country','period'],'new: country composition'),
        ('figA09_rank_definitions',timing/'rank_definition_estimates.csv',['country','period','rank_universe'],'new: ranking definition sensitivity')]:
        t=read(path)
        if len(t):
            # Limit influence graph to preregistered-for-this-revision aggregate exclusions; all individual exclusions remain in CSV.
            if 'exclusion' in t:t=t[t.exclusion.isin(['none','omit_top5','omit_top10'])]
            labels=t[labelparts].astype(str).copy()
            if 'rank_universe' in labels:
                labels['rank_universe']=labels.rank_universe.replace({'quartile_labels':'Official quartile labels',
                    'all_scored_sources':'All scored sources','journal_only':'Journals only'})
            t['label']=labels.agg(' | '.join,axis=1)
        coefficient(name,t,'label','excess_pct_expected',original)
    supply=composition/'journal_supply.pdf'
    if supply.exists():
        shutil.copy2(supply,out/'figA06_journal_supply.pdf')
        register('figA06_journal_supply','new: R2 journal landscape','supplement','Each journal is counted once per year; period lines pool journal-year records. Taking the best category changes the rank distribution. This is a supply diagnostic, not an adjustment for journal capacity.')
    # Main Table 1: percentages only, as requested by R1; sample audit belongs in supplement.
    rows=[]
    for c in countries:
        g=subset(d,c,years);row={'country':c}
        for q in ['Q1','Q2','Q3','Q4']:row[q+'_percent']=100*g.sjr_best_quartile.eq(q).mean()
        rows.append(row)
    save(pd.DataFrame(rows),out,'table01_quartile_percentages')
    register('table01_quartile_percentages.csv','Table 1','main','Official SCImago Q1-Q4 labels among matched publications with a valid reconstructed percentile. Sample counts, coverage and reconstruction agreement are reported separately.')
    for source,name,caption in [(main/'main_estimates.csv','table02_main_estimates','Pooled and period estimates with paper-bootstrap intervals and fit diagnostics.'),
                                (main/'descriptive_changes.csv','table03_descriptive_changes','Joint-paper-bootstrap descriptive changes; no causal difference-in-differences interpretation.')]:
        if source.exists():shutil.copy2(source,out/(name+'.csv'));register(name+'.csv','new compact results table','main',caption)
    # Boundary-focused additions keep original exhibit names intact.
    boundary=output_root/'boundary'
    for path in sorted(boundary.glob('*')):
        if path.suffix in ('.pdf','.png','.csv','.md'):
            shutil.copy2(path,out/path.name)
            if path.suffix=='.pdf':
                register(path.name,'new: boundary targeting','main candidate or supplement',
                    'Post-review exploratory boundary diagnostic. Common-axis normalised/relative plots and fixed-benchmark width profiles; see boundary_analysis_notes.md. No causal interpretation or significance-based window selection.')
            elif path.suffix=='.csv':
                register(path.name,'new: boundary targeting','supplement: journal-bootstrap robustness' if 'journal_robustness' in path.name else 'supporting numerical output',
                    'All widths and both thresholds retained. Intervals are pointwise; composition and supply checks are descriptive.')
    for path in sorted(main.glob('*journal*robustness.csv')):
        shutil.copy2(path,out/path.name)
        register(path.name,'new: journal-bootstrap robustness','supplement','Supplementary journal resampling; primary inference uses paper resampling.')
    uncertainty=output_root/'uncertainty'
    for path in sorted(uncertainty.glob('*')):
        if path.suffix in ('.pdf','.png','.csv','.md'):
            shutil.copy2(path,out/path.name)
            if path.suffix=='.pdf':
                register(path.name,'new: journal uncertainty','supplement with main-text summary',
                    'Journal contributions to approximate variance and comparison of paper/journal intervals. Fixed-benchmark interval is diagnostic only; see journal_uncertainty_notes.md. Variance shares are not shares of bunching or evidence of journal quality.')
            elif path.suffix=='.csv' and path.name!='journal_influence_all.csv':
                register(path.name,'new: journal uncertainty','supplement: journal-bootstrap robustness',
                    'Post-review uncertainty decomposition; all country-periods retained, with invalid-fit diagnostics.')
    # Index every numerical output, including tests not plotted.
    table_index=[]
    for directory in [main,timing,composition,boundary,uncertainty,output_root/'reconciliation']:
        for path in sorted(directory.glob('*.csv')):table_index.append({'section':directory.name,'file':str(path),'bytes':path.stat().st_size})
    save(pd.DataFrame(table_index),out,'all_analysis_outputs')
    quality=[]
    for item in table_index:
        t=read(Path(item['file']))
        if 'status' in t:
            counts=t.status.fillna('missing').value_counts()
            quality.extend(dict(file=item['file'],check='estimation status',value=k,count=v) for k,v in counts.items())
    near=read(main/'quartile_agreement_near_q1.csv')
    if len(near):quality.append(dict(file='quartile_agreement_near_q1.csv',check='minimum country-year agreement',value=near['mean'].min(),count=len(near)))
    save(pd.DataFrame(quality),out,'analysis_quality_checks')
    register('Appendix B','Appendix B','retired','No fiscal cost or inefficient-expenditure calculation. Historical policy exposure and welfare effects are not identified.','deliberately omitted')
    result=save(pd.DataFrame(manifest),out,'exhibit_manifest')
    (out/'figure_captions.md').write_text('# Exhibit captions and notes\n\n'+'\n'.join(captions))
    return result


def rank_definition_sensitivity(data_dir,papers,primary,primary_ranks,years,countries,periods,spec,reps,out):
    """Change ranking denominators on a common paper sample; never move ranks to fit Q labels."""
    import gc
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    current=primary_ranks.rank_universe.iloc[0]
    columns=['affil_country','scopus_paper_id','year','journal_id','running_var','sjr_best_quartile','reconstructed_q']
    frames={current:primary[columns].copy()};agreements=[]
    rank_years=set(years)|{y-1 for y in years}
    for definition in RANKING_DEFINITIONS:
        print(f'Ranking-definition sensitivity: {definition}',flush=True)
        if definition==current:
            ranks=primary_ranks
            frame=primary
        else:
            ranks,categories=load_rankings(data_dir,rank_years,rank_universe=definition)
            del categories
            frame=match_rankings(papers,ranks,audit_out=out/'ranking_definition_audits'/definition)
            frames[definition]=frame[columns].copy()
        for label,subset_ranks in [('all_labelled_sources',ranks),('journals',ranks[ranks['type'].str.lower().eq('journal')])]:
            for year,h in subset_ranks[subset_ranks.rank_year.isin(years)].groupby('rank_year'):
                expected=np.select([h.pct_average>=75,h.pct_average>=50,h.pct_average>=25],['Q1','Q2','Q3'],default='Q4')
                agree=pd.Series(expected,index=h.index).eq(h.sjr_best_quartile)
                near=h.pct_average.between(70,80)
                agreements.append(dict(rank_universe=definition,population=label,year=year,n=len(h),agreement=agree.mean(),near_n=int(near.sum()),near_agreement=agree[near].mean()))
        if definition!=current:del frame,ranks
        gc.collect()
    save(pd.DataFrame(agreements),out,'rank_definition_quartile_agreement')
    keys=['affil_country','scopus_paper_id']
    common=None;coverage=[]
    for definition,frame in frames.items():
        valid=frame[frame.running_var.notna()]
        coverage.append(valid.groupby(['affil_country','year']).size().rename('matched').reset_index().assign(rank_universe=definition))
        keyframe=valid[keys]
        common=keyframe.copy() if common is None else common.merge(keyframe,on=keys,validate='one_to_one')
    save(pd.concat(coverage,ignore_index=True),out,'rank_definition_available_coverage')
    save(common.groupby('affil_country').size().rename('common_papers').reset_index(),out,'rank_definition_common_sample')
    tables=[];changes=[]
    early=[y for y in years if y<=2019];late=[y for y in years if y>=2020]
    for definition,frame in frames.items():
        g=frame.merge(common,on=keys,validate='one_to_one')
        tab=run_groups(g,countries,periods,spec,reps)
        tab['rank_universe']=definition;tab['sample']='common across all three definitions'
        tab['role']='primary' if definition==current else 'sensitivity'
        tables.append(tab)
        if early and late:
            for country in countries:
                z=contrast([subset(g,country,late),subset(g,country,early)],[1,-1],spec,reps)
                changes.append(dict(rank_universe=definition,comparison=country+' later-minus-earlier',sample='common',**z))
            if {'Thailand','Singapore'}.issubset(countries):
                groups=[subset(g,'Thailand',late),subset(g,'Thailand',early),subset(g,'Singapore',late),subset(g,'Singapore',early)]
                changes.append(dict(rank_universe=definition,comparison='Thailand change minus Singapore change',sample='common',**contrast(groups,[1,-1,-1,1],spec,reps)))
        save(pd.concat(tables,ignore_index=True),out,'rank_definition_estimates')
        save(pd.DataFrame(changes),out,'rank_definition_changes')
        del g
        gc.collect()
    return pd.concat(tables,ignore_index=True)


def initialize_run_outputs(path, fresh=True, rank_universe="quartile_labels"):
    import shutil
    from datetime import datetime
    path=Path(path)
    if not fresh:
        import json
        for config_path in [path/'run_configuration.json',path/'main'/'run_configuration.json']:
            if config_path.exists():
                config=json.loads(config_path.read_text())
                if config.get('analysis_version')!=ANALYSIS_VERSION or config.get('rank_universe')!=rank_universe:
                    raise RuntimeError('Saved outputs use a different code/ranking definition. Set START_FRESH_RUN=True and run all cells.')
        path.mkdir(parents=True,exist_ok=True)
        return
    if path.exists() and any(path.iterdir()):
        destination=Path("output_archives")/(path.name+"_"+datetime.now().strftime("%Y%m%d_%H%M%S_%f"))
        destination.parent.mkdir(parents=True,exist_ok=True)
        shutil.move(str(path),str(destination))
        print("Previous outputs preserved at:",destination)
    path.mkdir(parents=True,exist_ok=True)


def boundary_profile(groups, weights=None, cutoff=75, widths=(1,2,3,5), reps=500,
                     mode='paper', seed=42):
    """Shared-bootstrap width profile with ONE fixed counterfactual per group/draw.

    All widths use the original degree-4, +/-15 fit, +/-5 exclusion, one-point bins.
    Paper draws preserve shared IDs across groups, conditional on membership counts.
    Journal draws are supplementary and keep complete journal histories together.
    """
    groups=[g.loc[g.running_var.notna()].copy() for g in groups]
    weights=np.ones(len(groups)) if weights is None else np.asarray(weights,float)
    if len(weights)!=len(groups) or not groups: raise ValueError('Groups and weights must agree')
    widths=tuple(widths)
    if not widths or len(set(widths))!=len(widths): raise ValueError('Widths must be nonempty and unique')
    if mode not in ('journal','paper'): raise ValueError('mode must be journal or paper')
    spec=specification(cutoff=cutoff,fit=(cutoff-15,cutoff+15))
    for width in widths: design(dict(spec,measure_width=width))
    try: fits=[point(g,spec) for g in groups]
    except ValueError as e:
        return pd.DataFrame([dict(measure_width=w,status='invalid: '+str(e),bootstrap=mode) for w in widths])
    metrics=('excess_pct_expected','B')
    def values(fs):
        result=[]
        for width in widths:
            totals=np.zeros(2)
            for weight,f in zip(weights,fs):
                mask=(f['centers']>=cutoff)&(f['centers']<cutoff+width)
                expected=f['counterfactual'][mask].sum()
                excess=f['counts'][mask].sum()-expected
                totals+=weight*np.array([100*excess/expected,excess])
            result.append(totals)
        return np.asarray(result)
    point_values=values(fits)
    rows=[]
    for i,width in enumerate(widths):
        row=dict(cutoff=cutoff,measure_width=width,exclusion_width=5,degree=4,
                 fit_low=cutoff-15,fit_high=cutoff+15,bin_width=1,
                 bootstrap=mode if len(groups)==1 else 'joint '+mode,
                 status='ok',reps_requested=reps,n=sum(len(g) for g in groups))
        row.update(zip(metrics,point_values[i]))
        if len(groups)==1:
            f=fits[0];mask=(f['centers']>=cutoff)&(f['centers']<cutoff+width)
            row.update(observed_window=f['counts'][mask].sum(),expected_window=f['counterfactual'][mask].sum(),
                       journals=groups[0].journal_id.nunique())
        rows.append(row)
    if not reps: return pd.DataFrame(rows)
    draws=[]
    draw=_histogram_drawer(groups,spec,mode,np.random.default_rng(seed))
    for _ in range(reps):
        counts=draw()
        try: draws.append(values([fit_counts(c,spec) for c in counts]))
        except ValueError: pass
    for row in rows:
        row.update(reps_valid=len(draws),invalid_fraction=1-len(draws)/reps)
        if len(draws)<max(2,.9*reps): row['status']='unstable bootstrap; intervals suppressed'
    if len(draws)>=max(2,.9*reps):
        a=np.asarray(draws)
        for i,row in enumerate(rows):
            for k,metric in enumerate(metrics):
                row[metric+'_se']=a[:,i,k].std(ddof=1)
                row[metric+'_lo'],row[metric+'_hi']=np.quantile(a[:,i,k],[.025,.975])
    return pd.DataFrame(rows)


def boundary_targeting_analysis(d,ranks,countries,periods,years,out,reps=500,widths=(1,2,3,5)):
    """Post-review boundary diagnostics; no selection of windows by significance.

    Returns tables and writes normalised, common-axis plots. Supply is all eligible
    ranked journal-years, not capacity or a model of country-specific outlet choice.
    """
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    estimates=[];changes=[];bins_rows=[];supply_rows=[];adjacent=[];exclusions=[];leaders=[]
    early=[y for y in years if y<=2019];late=[y for y in years if y>=2020]
    for cutoff in (75,50):
        spec=specification(cutoff=cutoff,fit=(cutoff-15,cutoff+15))
        for c in countries:
            for label,ys in periods.items():
                print(f'Boundary profiles: {c}, {label}, cutoff {cutoff}',flush=True)
                g=subset(d,c,ys)
                for mode in ('paper','journal'):
                    tab=boundary_profile([g],cutoff=cutoff,widths=widths,reps=reps,mode=mode)
                    estimates.append(tab.assign(country=c,period=label))
                try: f=point(g,spec)
                except ValueError: continue
                for center,observed,fitted in zip(f['centers'],f['counts'],f['counterfactual']):
                    if cutoff-15<=center<=cutoff+15:
                        bins_rows.append(dict(country=c,period=label,cutoff=cutoff,percentile=center,
                          observed=observed,fitted=fitted,n=f['n'],observed_pct=100*observed/f['n'],
                          fitted_pct=100*fitted/f['n'],relative_excess_pct=100*(observed/fitted-1)))
                r=ranks[ranks.rank_year.isin(ys)&ranks.pct_average.notna()].drop_duplicates(['rank_year','journal_id'])
                n_supply=len(r)
                for width in widths:
                    above=g.running_var.ge(cutoff)&g.running_var.lt(cutoff+width)
                    below=g.running_var.ge(cutoff-width)&g.running_var.lt(cutoff)
                    sa=int((r.pct_average.ge(cutoff)&r.pct_average.lt(cutoff+width)).sum())
                    sb=int((r.pct_average.ge(cutoff-width)&r.pct_average.lt(cutoff)).sum())
                    adjacent.append(dict(country=c,period=label,cutoff=cutoff,measure_width=width,
                        above_papers=int(above.sum()),below_papers=int(below.sum()),
                        above_below_ratio=above.sum()/below.sum() if below.sum() else np.nan,
                        n=f['n'],role='raw shape diagnostic; not a causal discontinuity estimate'))
                    supply_rows.append(dict(country=c,period=label,cutoff=cutoff,measure_width=width,
                        boundary_papers=int(above.sum()),paper_share_pct=100*above.mean(),
                        above_journal_years=sa,below_journal_years=sb,eligible_journal_years=n_supply,
                        journal_year_share_pct=100*sa/n_supply if n_supply else np.nan,
                        supply_above_below_ratio=sa/sb if sb else np.nan))
            if early and late:
                for mode in ('paper','journal'):
                    tab=boundary_profile([subset(d,c,late),subset(d,c,early)],[1,-1],cutoff,widths,reps,mode=mode)
                    changes.append(tab.assign(comparison=c+' later-minus-earlier'))
            # Select leaders by pooled counts in the original five-point window.
            pooled=subset(d,c,years);boundary=pooled[pooled.running_var.ge(cutoff)&pooled.running_var.lt(cutoff+5)]
            top=boundary.groupby('journal_id').size().sort_values(ascending=False).head(5)
            for jid,n in top.items():
                leaders.append(dict(country=c,cutoff=cutoff,journal_id=jid,boundary_papers=n,
                    journal=pooled.loc[pooled.journal_id.eq(jid),'journal'].iloc[0]))
            for label,ys in periods.items():
                g=subset(d,c,ys);pub=g.publisher.fillna('').str.lower()
                mdpi=pub.str.contains(r'mdpi|multidisciplinary digital publishing',regex=True)
                frontiers=pub.str.contains('frontiers',regex=False)
                masks={'all':np.ones(len(g),bool),'exclude_top5':~g.journal_id.isin(top.index)}
                if pub.str.strip().ne('').any():
                    masks.update(exclude_MDPI=~mdpi,exclude_Frontiers=~frontiers,exclude_both=~(mdpi|frontiers))
                for restriction,keep in masks.items():
                    tab=boundary_profile([g.loc[keep]],cutoff=cutoff,widths=widths,reps=0)
                    exclusions.append(tab.assign(country=c,period=label,restriction=restriction,
                        role='point-only composition sensitivity; restricted population and refitted benchmark'))
        if early and late and {'Thailand','Singapore'}.issubset(countries):
            gs=[subset(d,'Thailand',late),subset(d,'Thailand',early),subset(d,'Singapore',late),subset(d,'Singapore',early)]
            for mode in ('paper','journal'):
                tab=boundary_profile(gs,[1,-1,-1,1],cutoff,widths,reps,mode=mode)
                changes.append(tab.assign(comparison='Thailand change minus Singapore change'))
    tables={'boundary_width_estimates':pd.concat(estimates,ignore_index=True),
            'boundary_width_changes':pd.concat(changes,ignore_index=True) if changes else pd.DataFrame(columns=['comparison']),
            'boundary_density_bins':pd.DataFrame(bins_rows),'boundary_supply_comparison':pd.DataFrame(supply_rows),
            'boundary_adjacent_counts':pd.DataFrame(adjacent),'boundary_composition_sensitivity':pd.concat(exclusions,ignore_index=True) if exclusions else pd.DataFrame(),
            'boundary_leading_journals':pd.DataFrame(leaders)}
    for key in ('boundary_width_estimates','boundary_width_changes'):
        table=tables[key]
        if 'bootstrap' in table:
            journal=table.bootstrap.str.contains('journal')
            tables[key+'_journal_robustness']=table.loc[journal].reset_index(drop=True)
            tables[key]=table.loc[~journal].reset_index(drop=True)
    for name,table in tables.items(): save(table,out,name)
    density=tables['boundary_density_bins'];est=tables['boundary_width_estimates']
    figure_notes=[]
    for cutoff in (75,50):
        # Share of ALL matched country-period papers, not share of papers inside the plot.
        for metric,benchmark,suffix,ylabel in [
            ('observed_pct','fitted_pct','normalised','Share of matched publications per bin (%)'),
            ('relative_excess_pct',None,'relative','Excess relative to fitted bin count (%)')]:
            fig,axes=plt.subplots(len(countries),len(periods),squeeze=False,sharex=True,sharey=True,
                figsize=(4.5*len(periods),3.2*len(countries)))
            for i,c in enumerate(countries):
                for j,label in enumerate(periods):
                    ax=axes[i,j];t=density[(density.country==c)&(density.period==label)&(density.cutoff==cutoff)] if len(density) else pd.DataFrame()
                    if len(t):
                        ax.bar(t.percentile,t[metric],width=1,alpha=.55,label='Observed' if benchmark else 'Observed / fitted minus 1')
                        if benchmark:ax.plot(t.percentile,t[benchmark],'k--',label='Fixed benchmark')
                    ax.axvline(cutoff,color='black',lw=1);ax.axvspan(cutoff,cutoff+5,color='orange',alpha=.12)
                    if not benchmark:ax.axhline(0,color='black',lw=.7)
                    ax.set(title=f'{c}, {label}',xlim=(cutoff-15,cutoff+15),xlabel='Reconstructed best-category percentile')
                    if j==0:ax.set_ylabel(ylabel)
            axes[0,0].legend(fontsize=7);fig.tight_layout()
            name=f'boundary_q{1 if cutoff==75 else 2}_{suffix}'
            fig.savefig(out/(name+'.png'),dpi=170,bbox_inches='tight');fig.savefig(out/(name+'.pdf'),bbox_inches='tight');plt.close(fig)
            figure_notes.append(f'{name}: common axes across country-periods; one-point bins. Fourth-order polynomial fit over {cutoff-15}–{cutoff+15}, excluding {cutoff-5}–{cutoff+5}. Normalised shares divide by all matched country-period publications. Relative plots divide each bin by its fitted count. These are descriptive shapes, not identified behavioural or causal effects.')
        fig,axes=plt.subplots(1,len(countries),squeeze=False,sharey=True,figsize=(5*len(countries),4))
        for i,c in enumerate(countries):
            ax=axes[0,i]
            for label in periods:
                t=est[(est.country==c)&(est.period==label)&(est.cutoff==cutoff)&(est.bootstrap=='paper')].sort_values('measure_width')
                ax.plot(t.measure_width,t.excess_pct_expected,marker='o',label=label)
            ax.axhline(0,color='black',lw=.7);ax.set(title=c,xlabel='Points above boundary',xticks=list(widths))
        axes[0,0].set_ylabel('Excess over fitted window total (%)');axes[0,0].legend(fontsize=8);fig.tight_layout()
        name=f'boundary_q{1 if cutoff==75 else 2}_width_profile'
        fig.savefig(out/(name+'.png'),dpi=170,bbox_inches='tight');fig.savefig(out/(name+'.pdf'),bbox_inches='tight');plt.close(fig)
        figure_notes.append(f'{name}: point estimates across all requested widths, sharing the same fitted benchmark; no confidence bands shown. Paper intervals and joint-paper contrasts are in the primary CSV tables; journal results have a journal_robustness suffix. Widths are correlated diagnostics, not independent confirmations.')
    (out/'boundary_analysis_notes.md').write_text('# Boundary-targeting diagnostics\n\nPost-review exploratory additions prompted by inspection of the figures. Report the full width grid and both thresholds; do not choose a main window or bootstrap by significance. The original five-point analysis remains the reference. Q2 incentives require institutional documentation; Q2 is an additional potentially rewarded boundary, not a placebo.\n\n'+ '\n\n'.join(figure_notes)+'\n\nJournal supply counts available eligible journal-years, not journal capacity or country-specific accessible outlets. Publication/supply comparisons are descriptive; no uniform best-category distribution is assumed. Publisher/top-five exclusions change the sample and can remove genuine targeting.\n\nPaper intervals assume independent publication draws conditional on ranks. Journal draws keep full journal histories together and rankings fixed; they do not account for all author/university dependence. Paper bootstrap is the primary inference throughout; journal bootstrap is supplementary robustness. Joint paper comparisons resample unique Scopus IDs within group-membership strata, preserving overlap and group sizes. They condition on the observed overlap composition. Standard bin-regression residual bootstrap is not implemented in this version. A zero excess across a window does not imply an absent boundary jump. Post/pre contrasts are descriptive and do not identify reform effects.\n')
    return tables


def journal_influence_decomposition(g,spec=None):
    """First-order variance decomposition for 100*(observed/fitted - 1).

    Exact linear polynomial projection supplies each journal's contribution to
    the fitted WINDOW TOTAL. Contributions can be negative; they are algebraic
    influence terms, not journal-specific counterfactual paper predictions.
    The variance shares approximate the multinomial whole-journal bootstrap.
    """
    spec=spec or specification();g=g[g.running_var.notna()].copy()
    if g.journal_id.isna().any():raise ValueError('Missing journal ID')
    f=point(g,spec);edges,centers,mask,win=design(spec)
    codes,ids=pd.factorize(g.journal_id)
    if len(ids)<2:raise ValueError('Fewer than two journals')
    bins=np.minimum(np.searchsorted(edges,g.running_var,side='right')-1,len(centers)-1)
    # Aggregate sparse journal-bin cells to avoid a dense journal-by-bin matrix.
    cells=pd.DataFrame({'code':codes,'bin':bins}).value_counts().reset_index(name='papers')
    j=cells.code.to_numpy();b=cells['bin'].to_numpy();n=cells.papers.to_numpy()
    low,high=centers[mask].min(),centers[mask].max()
    x=2*(centers-low)/(high-low)-1
    V=np.polynomial.polynomial.polyvander(x,spec['degree'])
    projection=np.zeros(len(centers));projection[mask]=V[win].sum(axis=0)@np.linalg.pinv(V[mask])
    if not np.isclose(projection@f['counts'],f['expected_window'],rtol=1e-8,atol=1e-7):
        raise RuntimeError('Influence projection does not reproduce the fitted window')
    observed=np.bincount(j,weights=n*win[b],minlength=len(ids))
    expected=np.bincount(j,weights=n*projection[b],minlength=len(ids))
    total=np.bincount(j,weights=n,minlength=len(ids))
    ratio=f['observed_window']/f['expected_window']
    influence=observed-ratio*expected
    # Center explicitly: under the exact projection this sum is already zero.
    influence-=influence.mean()
    denom=np.square(influence).sum()
    names=g.drop_duplicates('journal_id').set_index('journal_id')['journal']
    table=pd.DataFrame({'journal_id':ids,'journal':[names[v] for v in ids],
        'total_papers':total,'boundary_papers':observed,
        'boundary_paper_share_pct':100*observed/observed.sum() if observed.sum() else np.nan,
        'fitted_window_contribution':expected,'linearised_influence':influence,
        'approx_variance_share_pct':100*influence**2/denom if denom else np.zeros(len(ids))})
    table=table.sort_values('approx_variance_share_pct',ascending=False).reset_index(drop=True)
    table['influence_rank']=np.arange(1,len(table)+1)
    table['cumulative_variance_share_pct']=table.approx_variance_share_pct.cumsum()
    info=dict(n=len(g),journals=len(ids),boundary_journals=int((observed>0).sum()),
        observed_window=f['observed_window'],expected_window=f['expected_window'],
        excess_pct_expected=f['excess_pct_expected'],
        observed_share_pct=100*f['observed_window']/f['n'],fitted_share_pct=100*f['expected_window']/f['n'],
        linearised_journal_se=100*np.sqrt(denom)/f['expected_window'],
        top2_variance_share_pct=table.head(2).approx_variance_share_pct.sum(),
        top5_variance_share_pct=table.head(5).approx_variance_share_pct.sum(),
        top10_variance_share_pct=table.head(10).approx_variance_share_pct.sum())
    return table,info,(j,b,n,len(ids)),f


def journal_uncertainty_analysis(d,countries,periods,out,reps=500,spec=None):
    """Explain Q1 interval width; does not select an inference method or identify motives."""
    spec=spec or specification();out=Path(out);out.mkdir(parents=True,exist_ok=True)
    summaries=[];influences=[];all_draws=[]
    for country in countries:
        for period,years in periods.items():
            print(f'Journal uncertainty: {country}, {period}',flush=True)
            g=subset(d,country,years)
            try:table,info,cells,f=journal_influence_decomposition(g,spec)
            except ValueError as e:
                summaries.append(dict(country=country,period=period,status='invalid: '+str(e)));continue
            influences.append(table.assign(country=country,period=period))
            info.update(country=country,period=period,cutoff=spec['cutoff'],status='ok',reps_requested=reps)
            j,b,n,G=cells;rng=np.random.default_rng(42);draws=[]
            for rep in range(reps):
                m=rng.multinomial(G,np.full(G,1/G))
                counts=np.bincount(b,weights=m[j]*n,minlength=len(f['counts']))
                try:z=fit_counts(counts,spec)
                except ValueError:continue
                obs=z['observed_window']/z['n'];cf=z['expected_window']/z['n']
                draws.append(dict(draw=rep,n=z['n'],observed_share_pct=100*obs,
                    fitted_share_pct=100*cf,excess_pct_expected=z['excess_pct_expected'],
                    fixed_benchmark_share_excess_pct=100*(obs/(f['expected_window']/f['n'])-1)))
            draws=pd.DataFrame(draws)
            info.update(reps_valid=len(draws),invalid_fraction=1-len(draws)/reps if reps else np.nan)
            valid=reps and len(draws)>=max(2,.9*reps)
            if reps and not valid:info['status']='unstable bootstrap; intervals suppressed'
            if len(draws):all_draws.append(draws.assign(country=country,period=period))
            if valid:
                for col in ['n','observed_share_pct','fitted_share_pct','excess_pct_expected','fixed_benchmark_share_excess_pct']:
                    info[col+'_journal_sd']=draws[col].std(ddof=1)
                    info[col+'_journal_lo'],info[col+'_journal_hi']=draws[col].quantile([.025,.975])
                info['observed_fitted_share_correlation']=draws.observed_share_pct.corr(draws.fitted_share_pct)
            paper=estimate(g,spec,reps=reps,mode='paper')
            info['paper_status']=paper['status']
            for col in ['excess_pct_expected_se','excess_pct_expected_lo','excess_pct_expected_hi']:
                info[col+'_paper']=paper.get(col,np.nan)
            summaries.append(info)
    summary=save(pd.DataFrame(summaries),out,'journal_uncertainty_summary')
    influence=save(pd.concat(influences,ignore_index=True) if influences else pd.DataFrame(),out,'journal_influence_all')
    if len(influence):save(influence[influence.influence_rank<=10],out,'journal_influence_top10')
    save(pd.concat(all_draws,ignore_index=True) if all_draws else pd.DataFrame(),out,'journal_bootstrap_components')
    # Paired panels for each country; pooled sample is the first supplied period.
    pooled=next(iter(periods))
    for country in countries:
        s=summary[(summary.country==country)&(summary.period==pooled)]
        t=influence[(influence.country==country)&(influence.period==pooled)].head(10) if len(influence) else pd.DataFrame()
        if s.empty or t.empty:continue
        s=s.iloc[0];fig,axes=plt.subplots(1,2,figsize=(13,5.5),gridspec_kw={'width_ratios':[1.5,1]})
        axes[0].barh(np.arange(len(t)),t.approx_variance_share_pct,color='#447A9C')
        axes[0].set_yticks(np.arange(len(t)),t.journal);axes[0].invert_yaxis()
        axes[0].set(xlabel='Share of approximate journal-bootstrap variance (%)',title='A. Journals driving uncertainty')
        intervals=[('Paper bootstrap','excess_pct_expected_lo_paper','excess_pct_expected_hi_paper'),
            ('Journal: fixed benchmark share\n(diagnostic only)','fixed_benchmark_share_excess_pct_journal_lo','fixed_benchmark_share_excess_pct_journal_hi'),
            ('Journal: refitted benchmark','excess_pct_expected_journal_lo','excess_pct_expected_journal_hi')]
        for i,(label,lo,hi) in enumerate(intervals):
            lower=s.get(lo,np.nan);upper=s.get(hi,np.nan)
            if np.isfinite(lower) and np.isfinite(upper):
                axes[1].plot([lower,upper],[i,i],lw=2,color='#447A9C')
                axes[1].plot(s.excess_pct_expected,i,'o',color='black')
        axes[1].set_yticks(range(3),[a[0] for a in intervals]);axes[1].invert_yaxis()
        axes[1].axvline(0,color='grey',lw=1,ls='--')
        axes[1].set(xlabel='Excess over fitted window total (%)',title='B. Point estimate and 95% intervals')
        fig.suptitle(f'{country}, {pooled}: Q1 boundary uncertainty',fontsize=13)
        fig.tight_layout()
        name='journal_uncertainty_'+country.lower()
        fig.savefig(out/(name+'.png'),dpi=180,bbox_inches='tight');fig.savefig(out/(name+'.pdf'),bbox_inches='tight');plt.close(fig)
    notes='''# Journal influence and uncertainty

This post-review diagnostic explains why paper and journal confidence intervals differ. It does not establish journal quality, ease of acceptance, motives, or the causal effects of rewards. No journal is classified as problematic from its influence.

All matched publications are retained. Journal resampling uses stable journal IDs across years and refits the original fourth-order Q1 counterfactual each draw. Seed 42 and the original factorisation order reproduce the existing journal bootstrap on the same sample. Paper resampling assumes independent publication draws. The output labels the method of each interval explicitly. The diagnostic does not change the main estimator or automatically select preferred inference.

Let O and E be observed and fitted totals inside the window, and O_j and E_j a journal's contributions to those totals. The polynomial fit is a linear projection, so the fitted total can be allocated algebraically across journals. Its weights can be negative; E_j is NOT a prediction of how many papers journal j would publish absent incentives. The journal's first-order contribution to ratio uncertainty is O_j - (O/E)*E_j. Squared, centred contributions divided by their sum yield the approximate variance shares. These are shares of uncertainty, NOT shares of observed bunching or of a causal effect. The summary compares the resulting first-order SE with the empirical bootstrap SE.

The fixed-benchmark diagnostic varies observed boundary share under the same journal draws while fixing the baseline fitted share. It isolates one source of movement. Its interval intentionally omits benchmark estimation uncertainty and is NOT an alternative confidence interval to use for inference. All share calculations divide by each draw's total N, avoiding a conflation with variation in sample size alone. Draws with invalid counterfactuals are counted; intervals are suppressed below 90% valid draws.

Figure A identifies the top ten journals by approximate variance share, irrespective of whether they contribute boundary papers. Figure B compares paper resampling, the fixed-benchmark diagnostic, and ordinary journal resampling. All have the same original point estimate. The leading journals' boundary-paper shares and fitted-window contributions are reported separately in journal_influence_top10.csv. Country-period estimates appear in journal_uncertainty_summary.csv; journal_influence_all.csv retains the full decomposition.

A few outlets may be channels for incentive-driven targeting, or may reflect changes in journal supply, or both. Concentrated influence alone cannot distinguish these explanations. Existing publisher and journal exclusion checks should be interpreted alongside the full-sample result; removing influential journals changes the population and can remove substantive responses as well as supply changes. Describe these diagnostics as developed during revision.
'''
    (out/'journal_uncertainty_notes.md').write_text(notes)
    return summary,influence
