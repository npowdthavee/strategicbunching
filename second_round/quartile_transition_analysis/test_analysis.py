import unittest
import numpy as np
import pandas as pd
from analyse_quartile_transitions import contrast,clean_transition,categories,match_events,estimates,v2_quartile

class Tests(unittest.TestCase):
    def test_v2_thresholds(self):
        x=pd.Series([0,24.999,25,49.999,50,74.999,75,100,np.nan])
        y=v2_quartile(x)
        self.assertEqual(y.iloc[:8].tolist(),['Q4','Q4','Q3','Q3','Q2','Q2','Q1','Q1'])
        self.assertTrue(pd.isna(y.iloc[8]))
    def test_clean_switch(self):
        self.assertTrue(clean_transition(['Q2']*3+['Q1']*3,'Q2','Q1'))
        self.assertFalse(clean_transition(['Q2']*3+['Q1','Q2','Q1'],'Q2','Q1'))
        self.assertFalse(clean_transition(['Q2','Q1','Q2']+['Q1']*3,'Q2','Q1'))
    def test_category_parse(self):
        self.assertEqual(categories('Economics (Q1); Finance (Q2)'),{'Economics','Finance'})
    def rows(self):
        return pd.DataFrame([dict(event=f'e{i}',source_id=s,treated=tr,weight=w,value=v) for i in range(3) for s,tr,w,v in [(f't{i}',1,1,2+i),('a',0,.5,1),('b',0,.5,0)]])
    def test_known_contrast(self):
        self.assertAlmostEqual(contrast(self.rows())['estimate'],2.5)
    def test_invariance(self):
        d=self.rows();base=contrast(d)
        d['value']+=d.event.map({'e0':10,'e1':-7,'e2':100})
        alt=contrast(d.sample(frac=1,random_state=2).reset_index(drop=True))
        for k in ['estimate','se']:self.assertAlmostEqual(base[k],alt[k])
    def test_full_dummy_regression(self):
        d=self.rows();x=np.column_stack([pd.get_dummies(d.event).to_numpy(),d.treated]);w=d.weight.to_numpy();y=d.value.to_numpy()
        inv=np.linalg.inv(x.T@(w[:,None]*x));b=inv@(x.T@(w*y));u=y-x@b
        scores=(x*(w*u)[:,None]);meat=np.zeros((4,4));g=d.source_id.nunique()
        for j in d.source_id.unique():
            s=scores[d.source_id.eq(j)].sum(axis=0);meat+=np.outer(s,s)
        se=np.sqrt((inv@meat@inv)[-1,-1]*g/(g-1))
        self.assertAlmostEqual(contrast(d)['estimate'],b[-1]);self.assertAlmostEqual(contrast(d)['se'],se)
    def test_invalid_weights(self):
        d=self.rows();d.loc[0,'weight']=2
        with self.assertRaises(AssertionError):contrast(d)
    def synthetic(self):
        rows=[]
        for j in range(7):
            for year in range(2016,2022):
                count=2 if year<2019 or j else 0 # retain zero after upgrade
                rows.append(dict(source_id=str(j),year=year,type='journal',quartile='Q1' if j==0 and year>=2019 else 'Q2',title=str(j),categories='Economics (Q2)',thai_articles=count,world_documents=100,sjr=1,log1p_thai=np.log1p(count),thai_per_10000_national=count,thai_per_1000_world=count*10,world_denominator_flag=False))
        return pd.DataFrame(rows)
    def test_match_and_zero_years(self):
        m,e,b,a=match_events(self.synthetic());self.assertEqual(len(e),1);self.assertEqual(len(m),36)
        self.assertEqual(m.loc[m.treated.eq(1)&m.relative_year.ge(0),'thai_articles'].sum(),0)
        r=estimates(m);v=r[(r.outcome=='thai_articles')&(r.period=='post_1_2')].estimate.iloc[0];self.assertEqual(v,-2)
    def test_reversal_exclusion(self):
        p=self.synthetic();p.loc[p.source_id.eq('0')&p.year.eq(2021),'quartile']='Q2'
        self.assertTrue(match_events(p)[0].empty)
    def test_missing_quartile_exclusion(self):
        p=self.synthetic();p['quartile']=p.quartile.astype('string')
        p.loc[p.source_id.eq('0')&p.year.eq(2021),'quartile']=pd.NA
        self.assertTrue(match_events(p)[0].empty)
    def test_missing_year_exclusion(self):
        p=self.synthetic();p=p[~(p.source_id.eq('0')&p.year.eq(2017))]
        self.assertTrue(match_events(p)[0].empty)
    def test_mismatched_field(self):
        p=self.synthetic();p.loc[p.source_id.eq('0'),'categories']='Physics (Q1)'
        self.assertTrue(match_events(p)[0].empty)
    def test_strict_sjr_caliper(self):
        p=self.synthetic();p.loc[p.source_id.eq('0'),'sjr']=100
        self.assertTrue(match_events(p,caliper=100,sjr_caliper=.25)[0].empty)
    def test_invalid_world_denominator(self):
        m,e,b,a=match_events(self.synthetic());m.loc[0,'world_denominator_flag']=True
        r=estimates(m);self.assertFalse(r.outcome.eq('thai_per_1000_world').any());self.assertTrue(r.outcome.eq('thai_articles').any())

if __name__=='__main__':unittest.main()
