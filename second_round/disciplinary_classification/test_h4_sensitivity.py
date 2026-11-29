"""Offline tests of the alternative H4 classification and bootstrap mechanics."""
import sys
from pathlib import Path
import unittest
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from h4_sensitivity import parse_areas,classify,paper_draws,journal_draws,fit_projection

class H4SensitivityTests(unittest.TestCase):
    def test_areas(self):
        self.assertEqual(classify(parse_areas('Social Sciences;Economics, Econometrics and Finance')),'A')
        self.assertEqual(classify(parse_areas('Chemistry;Medicine')),'B')
        self.assertEqual(classify(parse_areas('Medicine;Psychology')),'both')
        self.assertEqual(classify(parse_areas('Environmental Science')),'outside')
        self.assertEqual(classify(set()),'outside')

    def test_paper_joint_membership_resamples_fixed_strata(self):
        bins=np.array([74,75,75,80,79,75,74],dtype=int)
        memberships=np.array([[1,0,1,0],[1,0,0,1],[0,1,0,1],[0,1,1,0],
                              [1,0,1,0],[1,0,0,0],[0,0,0,0]],dtype=bool)
        draws=paper_draws(bins,memberships,100,42)
        self.assertEqual(draws.shape,(100,4,100))
        for j in range(4):
            self.assertTrue(np.all(draws[:,j,:].sum(axis=1)==memberships[:,j].sum()))
        # Every time a paper enters original A and alternative B its multiplicity
        # is shared across those groups in this membership stratum.
        self.assertTrue(np.all(draws[:,0,:].sum(axis=1)==4))

    def test_joint_cluster_bootstrap_exact_when_one_journal(self):
        ids=np.array(['journal1','journal1','journal1'])
        bins=np.array([75,75,76])
        flags=np.array([[1,0],[0,1],[1,0]],dtype=bool)
        draws=journal_draws(ids,bins,flags,100,17)
        self.assertTrue(np.all(draws[:,0,75]==1))
        self.assertTrue(np.all(draws[:,0,76]==1))
        self.assertTrue(np.all(draws[:,1,75]==1))

    def test_journal_pair_same_draws(self):
        ids=np.array(['a','a','b','b'])
        bins=np.array([75,76,75,76])
        flags=np.ones((4,2),dtype=bool)
        draws=journal_draws(ids,bins,flags,100,19)
        self.assertTrue(np.array_equal(draws[:,0,:],draws[:,1,:]))

    def test_projection_matches_reference(self):
        try:
            import bunching_tools as bt
        except ImportError:
            self.skipTest('Run with unchanged baseline bunching_tools.py on PYTHONPATH')
        spec=bt.specification()
        edges,mask,window,projection,_,_=fit_projection(bt,spec)
        rng=np.random.default_rng(42)
        for _ in range(20):
            counts=rng.poisson(300,100)
            reference=bt.fit_counts(counts,spec)
            expected=float(counts[mask]@projection[window,:].sum(axis=0))
            self.assertAlmostEqual(expected,reference['expected_window'],places=8)

if __name__=='__main__':unittest.main()
