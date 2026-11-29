import unittest
import numpy as np
import pandas as pd
from compare_periods import event_years,joint_contrast,matches

class PeriodTests(unittest.TestCase):
    def rows(self):
        return pd.DataFrame([dict(event=f'{per}_{i}',period=per,source_id=s,treated=tr,weight=w,value=v) for per,add in [('2016-2019',0),('2020-2025',2)] for i in range(3) for s,tr,w,v in [(f't{i}',1,1,2+i+add),('c0',0,.5,1),('c1',0,.5,0)]])
    def test_period_windows(self):
        self.assertEqual(list(event_years((2016,2019))),[2017,2018])
        self.assertEqual(list(event_years((2020,2025))),[2021,2022,2023,2024])
    def test_known_difference(self):
        z=joint_contrast(self.rows());self.assertAlmostEqual(z[0]['estimate'],2.5);self.assertAlmostEqual(z[1]['estimate'],4.5);self.assertAlmostEqual(z[2]['estimate'],2.)
    def test_full_dummy_joint_covariance(self):
        d=self.rows();post=d.period.eq('2020-2025').to_numpy();treat=d.treated.to_numpy()
        X=np.column_stack([pd.get_dummies(d.event).to_numpy(),treat*(~post),treat*post]);w=d.weight.to_numpy();y=d.value.to_numpy();inv=np.linalg.inv(X.T@(w[:,None]*X));b=inv@(X.T@(w*y));u=y-X@b
        scores=pd.DataFrame(X*(w*u)[:,None]).groupby(d.source_id.to_numpy()).sum().to_numpy();g=len(scores);cov=inv@(scores.T@scores)@inv*g/(g-1)
        r=joint_contrast(d)
        self.assertAlmostEqual(r[0]['covariance_pre_post'],cov[-2,-1])
        self.assertAlmostEqual(r[2]['se']**2,cov[-2,-2]+cov[-1,-1]-2*cov[-2,-1])
        self.assertGreater(r[0]['covariance_pre_post'],0)
    def test_event_shift_invariance(self):
        d=self.rows();a=joint_contrast(d);d.value+=d.event.map({e:i*10 for i,e in enumerate(d.event.unique())});b=joint_contrast(d.sample(frac=1,random_state=1).reset_index(drop=True))
        for x,y in zip(a,b):self.assertAlmostEqual(x['estimate'],y['estimate']);self.assertAlmostEqual(x['se'],y['se'])
    def synthetic(self):
        rows=[]
        for j in range(7):
            for year in range(2016,2020):
                n=2 if year==2016 or j else 0
                rows.append(dict(source_id=str(j),year=year,type='journal',quartile='Q1' if j==0 and year>=2017 else 'Q2',running_var=80 if j==0 and year>=2017 else 70,title=str(j),categories='Economics (Q2)',thai_articles=n,world_documents=100,sjr=1,log1p_thai=np.log1p(n),thai_per_10000_national=n,thai_per_1000_world=n*10,world_denominator_flag=False,official_best_quartile='Q1' if j==0 and year>=2017 else 'Q2'))
        return pd.DataFrame(rows)
    def test_matching_containment_and_zeros(self):
        m,e,a,b=matches(self.synthetic());self.assertEqual(len(e),1);self.assertEqual(e.year.iloc[0],2017)
        self.assertEqual(m.loc[m.treated.eq(1)&m.relative_year.eq(1),'thai_articles'].iloc[0],0)
        self.assertTrue((m.event_year+m.relative_year).between(2016,2019).all())
    def test_missing_rank(self):
        p=self.synthetic();p['quartile']=p.quartile.astype('string');p.loc[p.source_id.eq('0')&p.year.eq(2018),'quartile']=pd.NA
        self.assertTrue(matches(p)[0].empty)
    def test_reversal(self):
        p=self.synthetic();p.loc[p.source_id.eq('0')&p.year.eq(2018),'quartile']='Q2'
        self.assertTrue(matches(p)[0].empty)
if __name__=='__main__':unittest.main()
