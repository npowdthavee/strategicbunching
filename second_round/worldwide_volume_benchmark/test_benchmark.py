import unittest
import numpy as np
import pandas as pd
from check_worldwide_volume import expected_counts,area_list,summarise
class Tests(unittest.TestCase):
    def frame(self):
        return pd.DataFrame(dict(source_id=['a','b','c'],year=[2020]*3,thai_articles=[10.,0.,20.],world_documents=[100.,100.,400.],running_var=[75.,80.,65.],areas=['A','A; B','B']))
    def test_year_counts(self):
        p=self.frame();ex,_=expected_counts(p);np.testing.assert_allclose(ex,[5,5,20])
    def test_field_fraction(self):
        p=self.frame();ex,_=expected_counts(p,True);np.testing.assert_allclose(ex,[100*10/150,50*10/150+50*20/450,400*20/450]);self.assertAlmostEqual(ex.sum(),30)
    def test_years_independent(self):
        p=self.frame();q=p.copy();q.year=2021;q.thai_articles*=2;ex,_=expected_counts(pd.concat([p,q],ignore_index=True));np.testing.assert_allclose(ex,[5,5,20,10,10,40])
    def test_zero_thai_journals_retained(self):
        p=self.frame();ex,_=expected_counts(p);self.assertEqual(ex[1],5)
    def test_no_double_count_categories(self):
        self.assertEqual(area_list('A; B; A'),['A','B']);self.assertEqual(area_list(np.nan),['Unspecified'])
    def test_proportional_distribution(self):
        p=self.frame();p.thai_articles=p.world_documents*.1
        for field in [False,True]:
            ex,_=expected_counts(p,field);np.testing.assert_allclose(ex,p.thai_articles)
    def test_local_excludes_target(self):
        p=self.frame();ex,_=expected_counts(p,False,True);p.loc[0,'thai_articles']=1000;new,_=expected_counts(p,False,True);np.testing.assert_allclose(ex,new)
    def test_unsupported_field_missing(self):
        p=self.frame();p.loc[0,'areas']='Unique';ex,_=expected_counts(p,True,True);self.assertTrue(np.isnan(ex[0]))
    def test_half_open_window(self):
        p=self.frame();p['expected']=expected_counts(p)[0];r=summarise(p,'year');v=r[(r.period=='2016-2025')&r.lower.eq(75)&r.upper_exclusive.eq(80)].iloc[0];self.assertEqual(v.observed,10);self.assertEqual(v.expected,5);self.assertEqual(v.percent_difference,100)
if __name__=='__main__':unittest.main()
