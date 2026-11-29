import unittest
from pathlib import Path
import numpy as np
import pandas as pd
from compare_exclusions import Fitter,load_module,make_matrix,assignment,bootstrap,pct_interval

class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bt=load_module(Path(__file__).resolve().parents[1]);cls.f=Fitter(cls.bt)
    def catalog(self):
        return pd.DataFrame({'thai_total':[100,50,101,48,60,500],'window_total':[90,40,0,0,5,400]},index=['f1','f2','c1','c2','c3','c4'])
    def test_fitter_matches_frozen(self):
        rng=np.random.default_rng(71)
        for _ in range(20):
            counts=rng.poisson(150,size=100);a=self.f.fit(counts);b=self.bt.fit_counts(counts,self.bt.specification())
            np.testing.assert_allclose([a['expected'][0],a['excess'][0]],[b['expected_window'],b['excess_pct_expected']],atol=1e-9)
    def test_invalid_fits_not_coerced(self):
        for counts in [np.zeros(100),np.eye(100)[75]*100]:
            self.assertNotEqual(self.f.fit(counts)['status'][0],'ok');self.assertTrue(np.isnan(self.f.fit(counts)['excess'][0]))
    def test_half_open_histogram_and_endpoint(self):
        p=pd.DataFrame(dict(source_id=['a']*5,thai_articles=[1,2,3,4,5],running_var=[74.99,75,79.99,80,100]))
        ids,m=make_matrix(p);self.assertEqual(m[0,75:80].sum(),5);self.assertEqual(m[0,99],5);self.assertEqual(m.sum(),15)
    def test_distinct_nearest_volume_matches(self):
        ids,pairs=assignment(self.catalog(),['f1','f2'],['c1','c2','c3','c4']);self.assertEqual(ids,['c1','c2']);self.assertEqual(len(set(ids)),2)
    def test_selection_ignores_window_counts(self):
        c=self.catalog();a=assignment(c,['f1','f2'],['c1','c2','c3','c4'])[0];c.window_total=[0,0,500,800,1000,0]
        self.assertEqual(a,assignment(c,['f1','f2'],['c1','c2','c3','c4'])[0])
    def test_infeasible_matching_raises(self):
        with self.assertRaises(ValueError):assignment(self.catalog(),['f1','f2'],['c4'])
    def test_random_assignment_respects_caliper_unique(self):
        rng=np.random.default_rng(5)
        for _ in range(30):
            ids,pairs=assignment(self.catalog(),['f1','f2'],['c1','c2','c3','c4'],rng)
            self.assertEqual(len(set(ids)),2);self.assertTrue(pairs.thai_volume_ratio.between(.5,2).all())
    def test_exclusion_refits_benchmark(self):
        base=np.full(100,100.);removed=np.zeros(100);removed[60:70]=10;removed[80:90]=10
        a=self.f.fit(base);b=self.f.fit(base-removed)
        self.assertAlmostEqual(a['expected'][0],500);self.assertAlmostEqual(b['expected'][0],450);self.assertAlmostEqual(b['excess'][0],100/9)
    def test_joint_bootstrap_identical_exclusions(self):
        rng=np.random.default_rng(10);mat=rng.poisson(10,size=(12,100)).astype(float)
        d=bootstrap(mat,{'none':np.array([],int),'a':np.array([0,1]),'b':np.array([0,1])},self.f,100,9)
        np.testing.assert_allclose(d.a,d.b);np.testing.assert_allclose((d.a-d.b),0)
    def test_weighted_histogram_equals_duplicated_journals(self):
        m=np.arange(400).reshape(4,100);w=np.array([2,0,1,3]);np.testing.assert_array_equal(w@m,np.repeat(m,w,axis=0).sum(axis=0))
    def test_intervals_suppress_unstable(self):
        lo,hi,n=pct_interval(np.array([np.nan]*11+list(range(89))),100);self.assertTrue(np.isnan(lo));self.assertEqual(n,89)
if __name__=='__main__':unittest.main()
