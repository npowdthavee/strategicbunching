import unittest
import numpy as np
import pandas as pd
from check_worldwide_volume import expected_counts,summarise
from journal_bootstrap import Model,WINDOWS,PERIODS,interval

class BootstrapTests(unittest.TestCase):
    def frame(self):
        rows=[]
        for year in [2018,2021]:
            for j,(pct,area,thai,world) in enumerate([(65,'A',2,100),(82,'B',4,80),(75,'A; B',10,200),(79,'A',3,50),(80,'B',0,120),(71,'A',5,70)]):
                rows.append(dict(source_id=str(j),year=year,running_var=pct,areas=area,thai_articles=thai*(1+(year==2021)*(j%2)),world_documents=world))
        return pd.DataFrame(rows)
    def test_weighted_matches_explicit_cluster_resampling(self):
        p=self.frame();weights=np.array([2,1,3,0,1,2]);resampled=pd.concat([p[p.source_id.eq(str(j))] for j,count in enumerate(weights) for _ in range(count)],ignore_index=True)
        for field in [False,True]:
            for local in [False,True]:
                actual=Model(p,field,local).evaluate(weights)[...,0]
                d=resampled.copy();d['expected']=expected_counts(d,field,local)[0]
                reference=summarise(d,'x')
                for i,period in enumerate(PERIODS):
                    for w,(lo,hi) in enumerate(WINDOWS):
                        r=reference[reference.period.eq(period)&reference.lower.eq(lo)&reference.upper_exclusive.eq(hi)].iloc[0]
                        np.testing.assert_allclose(actual[i,w],[r.observed,r.expected],rtol=1e-12)
    def test_same_journal_weights_across_periods(self):
        p=self.frame();p['thai_articles']=p.world_documents*.1
        for field in [False,True]:
            m=Model(p,field,False);v=m.evaluate(np.array([2,1,3,1,1,2]))
            np.testing.assert_allclose(v[:,:,0],v[:,:,1],rtol=1e-12)
            ratios=v[:,:,0]/v[:,:,1];np.testing.assert_allclose(ratios[2]-ratios[1],0,atol=1e-12)
    def test_no_reference_is_invalid_not_zero(self):
        p=self.frame();p.loc[p.source_id.eq('2'),'areas']='Unique'
        v=Model(p,True,True).evaluate(np.ones(6));self.assertTrue(np.isnan(v[0,3,1,0]))
    def test_interval_quantiles_and_invalid_limit(self):
        self.assertEqual(interval(np.arange(101)),(2.5,97.5,101))
        lo,hi,n=interval(np.array([np.nan]*10+list(range(90))));self.assertTrue(np.isnan(lo));self.assertEqual(n,90)
    def test_batch_matches_single_weights(self):
        m=Model(self.frame(),True,True);w=np.array([[2,1,3,1,1,2],[1,3,1,2,2,1]]).T
        v=m.evaluate(w)
        for k in range(2):np.testing.assert_allclose(v[...,k],m.evaluate(w[:,k])[...,0])
if __name__=='__main__':unittest.main()
