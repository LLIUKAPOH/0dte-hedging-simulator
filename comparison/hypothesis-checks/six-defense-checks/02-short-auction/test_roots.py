# Implementation prepared with OpenAI Codex (https://openai.com/codex/).
import unittest

import numpy as np
from scipy.special import ndtr

from equilibrium import choose,enumerate_roots
from run import independent_roots


class Equilibria(unittest.TestCase):
    def solve(self,a,b,m,w):
        basics=[np.atleast_1d(x) for x in (b,m,w)]
        roots,n,stable,_=enumerate_roots(a,*basics)
        return roots[0,:n[0]],stable[0,:n[0]]

    def test_three_and_selectors(self):
        a,b,w=.1,-.05,.01
        m=-.5*w*w
        r,stable=self.solve(a,b,m,w)
        np.testing.assert_allclose(r,independent_roots(a,b,m,w),atol=1e-13,rtol=0)
        np.testing.assert_array_equal(stable,[True,False,True])
        p,an=choose(r[None,:],stable[None,:],np.array([.01]))
        self.assertEqual((p[0],an[0]),(1,2))

    def test_touches_including_both_turning_points(self):
        a,w,m=.1,.01,0
        critical=w*np.sqrt(2*np.log(a/(np.sqrt(2*np.pi)*w)))
        for side in (-1,1):
            turning=-m-.5*w*w+side*critical
            b=turning-a*ndtr((m+turning)/w+.5*w)
            r,stable=self.solve(a,b,m,w)
            self.assertEqual(len(r),2)
            np.testing.assert_allclose(r[~stable],[turning],atol=1e-14)

    def test_unique_in_both_slope_regimes(self):
        for a,b,w,m in ((.1,.04,.01,0),(.01,-.005,.1,0),(.01,-.005,.1,30)):
            r,_=self.solve(a,b,m,w)
            self.assertEqual(len(r),1)
            np.testing.assert_allclose(r,independent_roots(a,b,m,w),atol=1e-13)

    def test_boundary_of_monotonicity(self):
        w=.01; a=np.sqrt(2*np.pi)*w; b=-a/2
        r,_=self.solve(a,b,-.5*w*w,w)
        self.assertEqual(len(r),1)
        self.assertLess(abs(r[0]),1e-8)

    def test_anchor_is_price_without_new_dealer_order(self):
        r=np.array([[-.5,.1,.7],[-.4,np.nan,np.nan]])
        stable=np.array([[True,False,True],[True,False,False]])
        p,an=choose(r,stable,np.array([.44,.8]))
        np.testing.assert_array_equal(p,[1,0])
        np.testing.assert_array_equal(an,[2,0])


if __name__=="__main__":
    unittest.main()
