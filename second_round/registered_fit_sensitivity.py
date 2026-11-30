"""Registered-fit sensitivity (Section 4.6 / Appendix A9).

Uses the original source-year panel and v2 estimator; this is not exact
replication of the registered primary-ASJC running variable.
"""
import argparse,sys,re
from pathlib import Path
import numpy as np,pandas as pd
from scipy.stats import norm
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--panel',type=Path,required=True)
p.add_argument('--rank-dir',type=Path,required=True)
p.add_argument('--module-dir',type=Path,default=Path(__file__).resolve().parents[1])
p.add_argument('--out',type=Path,required=True)
a=p.parse_args()
sys.path.insert(0,str(a.module_dir.resolve()))
import bunching_tools as bt
assert bt.ANALYSIS_VERSION=='paper-primary-v4'
D=a.rank_dir; output=a.out
output.parent.mkdir(parents=True,exist_ok=True)
d=pd.read_csv(a.panel,dtype={'source_id':str}); d=d[d.thai_articles.gt(0)&d.running_var.notna()].copy(); print('matched',d.thai_articles.sum()); assert d.thai_articles.sum()==174790
maps=[]
for y in range(2016,2026):
 r=pd.read_csv(D/f'scimagojr {y}.csv',sep=';',dtype=str).fillna(''); r.columns=[re.sub(r'\s+','_',v.strip().lower()) for v in r.columns]; r['source_id']=r.sourceid; r['sjr_score']=pd.to_numeric(r.sjr.str.replace(',','.',regex=False),errors='coerce'); r=r[r.sjr_best_quartile.isin(['Q1','Q2','Q3','Q4'])&r.sjr_score.notna()].copy()
 for mode,col in [('first_category','categories'),('first_area','areas')]:
  s=r[['source_id','sjr_score',col]].copy(); s['label']=s[col].str.split(';'); s['order']=s.label.map(lambda z:list(range(len(z)))); s=s.explode(['label','order']); s['label']=s.label.str.strip()
  if mode=='first_category':
   s=s[s.label.str.contains(r'\(Q[1-4]\)\s*$',regex=True)].copy(); s['label']=s.label.str.replace(r'\s*\(Q[1-4]\)\s*$','',regex=True)
  s=s[s.label.ne('')].copy(); s['pct']=s.groupby('label').sjr_score.rank(method='average',pct=True)*100
  a1=s[s.order.eq(0)][['source_id','pct']].rename(columns={'pct':mode}); a1['year']=y; maps.append(a1)
for mode in ['first_category','first_area']:
 a1=pd.concat([x for x in maps if mode in x]); d=d.merge(a1,on=['source_id','year'],how='left',validate='many_to_one')
print('coverage',[(v,d.loc[d[v].notna(),'thai_articles'].sum()) for v in ['running_var','first_category','first_area']])
def run(g,var,fit,deg,mode,reps=2000):
 g=g[g[var].notna()]; spec=bt.specification(fit=fit,degree=deg); edges,x,mask,w=bt.design(spec); local=(x>=fit[0])&(x<=fit[1]); bins=np.minimum(np.searchsorted(edges,g[var],side='right')-1,len(x)-1); counts=np.bincount(bins,weights=g.thai_articles,minlength=len(x)); n=int(counts.sum())
 V=np.polynomial.polynomial.polyvander((x-np.mean(x[mask]))/(np.ptp(x[mask])/2),deg); A=V@np.linalg.pinv(V[mask]);
 def evaluate(h):
  h=np.atleast_2d(h); cf=h[:,mask]@A.T; obs=h[:,w].sum(1); exp=cf[:,w].sum(1); val=(obs-exp)/exp*100; ok=(cf[:,local]>0).all(1); winok=(cf[:,w]>0).all(1); return val,ok,winok,cf,obs,exp
 p,ok,winok,cf,obs,exp=evaluate(counts); rng=np.random.default_rng(42)
 if mode=='paper': hs=rng.multinomial(n,counts/n,size=reps)
 else:
  codes,ids=pd.factorize(g.source_id); mat=np.zeros((len(ids),len(x))); np.add.at(mat,(codes,bins),g.thai_articles); hs=np.vstack([rng.multinomial(len(ids),np.full(len(ids),1/len(ids)),size=100)@mat for _ in range(reps//100)])
 v,o,wo,_,_,_=evaluate(hs); q=np.quantile(v[wo],[.025,.975]); se=v[wo].std(ddof=1); strict_q=np.quantile(v[o],[.025,.975]) if ok[0] and o.mean()>=.9 else [np.nan,np.nan]
 return dict(variable=var,fit=str(fit),degree=deg,n=n,bootstrap=mode,observed=obs[0],expected=exp[0],excess=p[0],global_valid=bool(ok[0]),minimum_fit=cf[0,local].min(),window_valid=bool(winok[0]),global_valid_draws=int(o.sum()),window_valid_draws=int(wo.sum()),reps=reps,strict_lo=strict_q[0],strict_hi=strict_q[1],window_only_lo=q[0],window_only_hi=q[1],window_only_se=se,one_sided_normal_p=norm.sf(p[0]/se))
rows=[]
for var,fit,deg in [('running_var',(60,90),4),('running_var',(0,100),5),('first_category',(0,100),5),('first_area',(0,100),5)]:
 for mode in ['paper','journal']:
  a1=run(d,var,fit,deg,mode); rows.append(a1); print(a1,flush=True)
pd.DataFrame(rows).to_csv(output,index=False)
