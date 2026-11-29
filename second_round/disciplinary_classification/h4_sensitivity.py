#!/usr/bin/env python3
"""Reproducible alternative SCImago disciplinary classification for preregistered H4.

Uses unmodified baseline v2 `prepare`, `specification`, `design`, and `fit_counts`.
For efficient bootstraps, calculates exactly the same least-squares polynomial
counterfactual by precomputing its fixed projection onto the 75–80 window.
No network calls. Uses the existing Thai raw-data handover and annual rankings.
"""
from __future__ import annotations
import argparse,json,sys
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.sparse import coo_matrix

AREA_A={'Social Sciences','Economics, Econometrics and Finance','Business, Management and Accounting','Psychology'}
AREA_B={'Medicine','Physics and Astronomy','Engineering','Chemistry'}
QUERY_A={'SOCI','ECON','BUSI','PSYC'}
QUERY_B={'MEDI','PHYS','ENGI','CHEM'}
LABELS=['original_A','original_B','alternative_A','alternative_B']


def parse_areas(s):
    return {t.strip() for t in s.split(';') if t.strip()} if isinstance(s,str) else set()


def classify(areas):
    a=bool(areas & AREA_A);b=bool(areas & AREA_B)
    return 'both' if a and b else ('A' if a else ('B' if b else 'outside'))


def map_categories(papers,ranks,categories):
    cat=categories.merge(ranks[['rank_year','journal_id','areas']],on=['rank_year','journal_id'],how='inner',validate='many_to_one')
    cat['areas_set']=cat.areas.map(parse_areas)
    one=cat[cat.areas_set.map(len).eq(1)].copy()
    one['area']=one.areas_set.map(lambda x:next(iter(x)))
    bycat=one.groupby('category_list').area
    card=bycat.nunique()
    unambiguous=bycat.first().loc[card.eq(1)]
    cat['mapped_area']=cat.category_list.map(unambiguous)
    # An exact tie for the maximum reconstructed category percentile retains all tied areas.
    maxpct=cat.groupby(['rank_year','journal_id']).pct_average.transform('max')
    winners=cat[cat.pct_average.eq(maxpct)]
    area_sets=winners.groupby(['rank_year','journal_id']).mapped_area.agg(lambda s:set(s.dropna()))
    labels=area_sets.map(lambda a:classify(a) if a else 'unmapped').rename('alternative_group')
    papers=papers.merge(labels,left_on=['year','journal_id'],right_index=True,how='left',validate='many_to_one')
    papers.alternative_group=papers.alternative_group.fillna('unmapped')
    audit={'granular_categories':int(cat.category_list.nunique()),
           'consistently_mapped_categories':int(len(unambiguous)),
           'categories_with_conflicting_single_area_evidence':int(card.gt(1).sum()),
           'categories_without_single_area_evidence':int(cat.category_list.nunique()-len(card)),
           'tied_best_category_journal_years':int(winners.groupby(['rank_year','journal_id']).size().gt(1).sum())}
    return papers,audit


def fit_projection(bt,spec):
    edges,c,mask,win=bt.design(spec)
    # X is only evaluated on the EXACT 20 fitting bins as Polynomial.fit does.
    # Different polynomial basis scalings span the same least-squares column space.
    v=np.polynomial.polynomial.polyvander((c-75)/15,spec['degree'])
    projection=np.linalg.pinv(v[mask],rcond=1e-13)
    fit_weights=v@projection              # 100 x 20
    observed_weights=win.astype(float)
    expected_weights=fit_weights[win,:].sum(axis=0)
    return edges,mask,win,fit_weights,observed_weights,expected_weights



def group_bins(df, edges, cols):
    bins=np.searchsorted(edges,df.running_var.to_numpy(),side='right')-1
    bins=np.clip(bins,0,len(edges)-2)
    flags=np.stack([df[col].eq(label).to_numpy() for col,label in cols],axis=1)
    counts=np.stack([np.bincount(bins[flags[:,i]],minlength=100) for i in range(len(cols))])
    return bins,flags,counts


def paper_draws(bins,flags,reps,seed):
    """Joint paper bootstrap within membership strata across input group columns."""
    rng=np.random.default_rng(seed)
    g=flags.shape[1]
    if g>8: raise ValueError('too many group columns')
    codes=flags.astype(int)@(1<<np.arange(g))
    out=np.zeros((reps,g,100),dtype=float)
    for code in np.unique(codes):
        if code==0:continue
        sub=bins[codes==code]
        freq=np.bincount(sub,minlength=100)
        s=rng.multinomial(len(sub),freq/freq.sum(),size=reps)
        for j in range(g):
            if int(code)&(1<<j):out[:,j,:]+=s
    return out


def journal_draws(journals,bins,flags,reps,seed,batch=64):
    """Exactly resample the union of involved journal clusters with replacement."""
    active=flags.any(axis=1)
    jidx,unique=pd.factorize(np.asarray(journals)[active],sort=True)
    nj=len(unique)
    narrow_flags=flags[active]
    narrow_bins=bins[active]
    mats=[]
    for i in range(flags.shape[1]):
        chosen=narrow_flags[:,i]
        mat=coo_matrix((np.ones(chosen.sum(),float),
                        (jidx[chosen],narrow_bins[chosen])),shape=(nj,100)).tocsr()
        mats.append(mat)
    out=np.zeros((reps,flags.shape[1],100),float)
    rng=np.random.default_rng(seed)
    for start in range(0,reps,batch):
        size=min(batch,reps-start)
        sample=rng.multinomial(nj,np.full(nj,1/nj),size=size)
        for g,mat in enumerate(mats):
            out[start:start+size,g,:]=np.asarray(mat.T@sample.T).T
    return out


def calculations(bt,spec,actual,draws,projection):
    edges,c,fitmask,window=bt.design(spec)
    expected_weights=projection[window,:].sum(axis=0)
    exp=draws[...,fitmask]@expected_weights
    obs=draws[...,window].sum(axis=-1)
    local=(c>=spec['fit'][0])&(c<=spec['fit'][1])
    full_fit=draws[...,fitmask]@projection[local,:].T
    valid=(exp>0).all(axis=-1)&(full_fit>0).all(axis=-1).all(axis=-1)&np.isfinite(exp).all(axis=-1)
    return 100*(obs[valid]/exp[valid]-1),int(valid.sum())


def bootstrap_pair(df,bt,spec,projection,cols,classification,reps,seed):
    edges,_,_,_=bt.design(spec)
    bins,flags,counts=group_bins(df,edges,cols)
    grouprows=[]
    for i,(col,label) in enumerate(cols):
        fit=bt.fit_counts(counts[i],spec)
        group=df.loc[flags[:,i]]
        reference=bt.point(group,spec)
        assert np.isclose(reference['excess_pct_expected'],fit['excess_pct_expected'])
        grouprows.append({'classification':classification,'group':label,
                          'n_papers':int(len(group)),'n_journals':int(group.journal_id.nunique()),
                          'observed_window':int(fit['observed_window']),
                          'expected_window':float(fit['expected_window']),
                          'excess_papers':float(fit['B']),
                          'excess_pct':float(fit['excess_pct_expected'])})
    contrast={'comparison':classification+'_A_minus_B',
              'delta_pp':float(grouprows[0]['excess_pct']-grouprows[1]['excess_pct'])}
    for mode in ('paper','journal'):
        # Match the baseline individual group bootstrap: paper draws resample
        # each group; journal draws sample ONLY journals in that group.
        for i in range(2):
            if mode=='paper':
                draw=paper_draws(bins,flags[:,[i]],reps,seed+i*79)
            else:
                draw=journal_draws(df.journal_id.to_numpy(),bins,flags[:,[i]],reps,seed+500+i*79)
            vals,n=calculations(bt,spec,counts[i],draw,projection)
            if n<.9*reps:raise RuntimeError(f'{classification} {i} {mode}: only {n} valid draws')
            grouprows[i][mode+'_lo'],grouprows[i][mode+'_hi']=np.quantile(vals[:,0],[.025,.975]).tolist()
            grouprows[i][mode+'_valid']=n
        if mode=='paper':draw=paper_draws(bins,flags,reps,seed+800)
        else:draw=journal_draws(df.journal_id.to_numpy(),bins,flags,reps,seed+900)
        vals,n=calculations(bt,spec,counts,draw,projection)
        if n<.9*reps:raise RuntimeError(f'{classification} contrast {mode}: {n} valid draws')
        contrast[mode+'_lo'],contrast[mode+'_hi']=np.quantile(vals[:,0]-vals[:,1],[.025,.975]).tolist()
        contrast[mode+'_valid']=n
    return grouprows,contrast


def bootstrap_change(df,bt,spec,projection,col_new,col_old,name,reps,seed):
    edges,_,_,_=bt.design(spec)
    cols=[(col_new,'A'),(col_new,'B'),(col_old,'A'),(col_old,'B')]
    bins,flags,counts=group_bins(df,edges,cols)
    points=[bt.fit_counts(counts[i],spec)['excess_pct_expected'] for i in range(4)]
    change={'comparison':name+'_minus_original',
            'delta_pp':float(points[0]-points[1]-points[2]+points[3])}
    for mode in ('paper','journal'):
        draw=paper_draws(bins,flags,reps,seed) if mode=='paper' else journal_draws(df.journal_id.to_numpy(),bins,flags,reps,seed+500)
        vals,n=calculations(bt,spec,counts,draw,projection)
        if n<.9*reps:raise RuntimeError(f'{name} change {mode}: {n} valid draws')
        delta=vals[:,0]-vals[:,1]-vals[:,2]+vals[:,3]
        change[mode+'_lo'],change[mode+'_hi']=np.quantile(delta,[.025,.975]).tolist()
        change[mode+'_valid']=n
    return change


def evaluate(df,bt,reps,seed,out):
    spec=bt.specification(cutoff=75,width=5,fit=(60,90),degree=4,bin_width=1)
    edges,mask,win,projection,_,_=fit_projection(bt,spec)
    # Random simulated count vectors verify algebraic equality to v2 Polynomial.fit.
    for k in range(10):
        rng=np.random.default_rng(seed+k)
        fake=rng.poisson(300,size=100)
        original=bt.fit_counts(fake,spec)
        expected=fake[mask]@projection[win,:].sum(axis=0)
        if not np.isclose(expected,original['expected_window'],rtol=1e-11,atol=1e-8):
            raise AssertionError('Projection differs from unmodified v2 polynomial fit')
    rows=[]; contrasts=[]
    designs=[('original_subject_query','original_group'),
             ('journal_broad_area_exclusive','broad_area_group'),
             ('alternative_best_category_area','alternative_group')]
    for i,(name,col) in enumerate(designs):
        print(f'Bootstrapping {name}...',flush=True)
        gr,con=bootstrap_pair(df,bt,spec,projection,[(col,'A'),(col,'B')],name,reps,seed+2000*i)
        rows.extend(gr);contrasts.append(con)
    for i,(name,col) in enumerate(designs[1:]):
        print(f'Paired change: {name} vs original...',flush=True)
        contrasts.append(bootstrap_change(df,bt,spec,projection,col,'original_group',name,reps,seed+6500+1000*i))
    table=pd.DataFrame(rows);diff=pd.DataFrame(contrasts)
    table.to_csv(out/'h4_estimates.csv',index=False)
    diff.to_csv(out/'h4_contrasts.csv',index=False)
    return table,diff,spec


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--data-dir',type=Path,required=True)
    p.add_argument('--module-dir',type=Path,required=True)
    p.add_argument('--out',type=Path,default=Path('outputs/h4_sensitivity'))
    p.add_argument('--bootstrap',type=int,default=2000)
    p.add_argument('--seed',type=int,default=20261129)
    a=p.parse_args(argv)
    a.out.mkdir(parents=True,exist_ok=True)
    sys.path.insert(0,str(a.module_dir.resolve()))
    import bunching_tools as bt
    if bt.ANALYSIS_VERSION!='paper-primary-v4':raise RuntimeError('Incorrect baseline v2 helper')
    print('Matching Thai papers using unchanged v2 procedure...',flush=True)
    d,ranks,categories,_=bt.prepare(a.data_dir,a.out/'match_audit',list(range(2016,2026)),
                                     ['Thailand'],require_lag=False,rank_universe='quartile_labels')
    valid=d[d.running_var.notna()].copy()
    if len(valid)!=174790 or valid.scopus_paper_id.nunique()!=174790:raise AssertionError('V2 matched sample mismatch')
    valid['original_group']=np.select([valid.subject_code.isin(QUERY_A),valid.subject_code.isin(QUERY_B)],['A','B'],default='outside')
    valid['broad_area_group']=valid.areas.map(lambda x:classify(parse_areas(x)))
    valid,mapaudit=map_categories(valid,ranks,categories)
    checks={'alternative_group':{'A':17585,'B':65687,'outside':91513,'unmapped':3,'both':2},
            'broad_area_group':{'A':20163,'B':91537,'outside':57993,'both':5097}}
    for k,expected in checks.items():
        counts=valid[k].value_counts().to_dict()
        if counts!=expected:raise AssertionError(f'{k}: {counts} != {expected}')
    if valid.original_group.isin(['A','B']).sum()!=68002:raise AssertionError('Original H4 count mismatch')
    for name in ['broad_area_group','alternative_group']:
        pd.crosstab(valid.original_group,valid[name]).to_csv(a.out/f'{name}_crosstab.csv')
    estimates,contrasts,spec=evaluate(valid,bt,a.bootstrap,a.seed,a.out)
    meta={'reference_n':len(valid),'original_h4_n':68002,
          'best_area_counts':checks['alternative_group'],
          'broad_area_counts':checks['broad_area_group'],
          'mapping':mapaudit,'bootstrap':a.bootstrap,'seed':a.seed,'specification':spec,
          'inference':'pointwise joint bootstrap with original paper- and journal-level resampling; polynomial refitted algebraically; group, contrast, and paired reclassification change intervals',
          'interpretation':'exploratory, no substitute for registered H4; broad-area exclusivity is outcome-independent; best-category group is linked to outcome rank'}
    (a.out/'metadata.json').write_text(json.dumps(meta,indent=2))
    print('RESULTS\n',estimates.to_string(index=False),'\nCONTRASTS\n',contrasts.to_string(index=False),flush=True)
    return estimates,contrasts

if __name__=='__main__':main()
