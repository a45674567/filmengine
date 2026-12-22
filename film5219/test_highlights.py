import unittest
import numpy as np
from develop import profiles,viewer,render,positive
from highlight_check import ramp
from camera import srgb,projection

class HighlightTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ps=profiles()
        cls.inv=np.array([[1.63606173,-.11516476,-.00474023],[-.44861873,1.48897078,-.32360125],
                          [-.187443,-.37380602,1.32834148]])
        cls.v=viewer(cls.ps,cls.inv,5500)

    def test_ramp_is_neutral_and_monotone(self):
        for k in (3200,5500):
            ev,before,after=ramp(self.ps,viewer(self.ps,self.inv,k))
            self.assertGreater(np.ptp(before[200]),8.)
            self.assertLess(np.ptp(after,axis=1).max(),.04)
            self.assertTrue(np.all(np.diff(after,axis=0)>=-1e-7))
            self.assertLess(abs((before-after)@np.array([.2126,.7152,.0722])).max(),1.)

    def test_public_shadows_and_midgray_unchanged(self):
        for ev in (-5.,-1.,0.):
            scan=render(np.full((6,6,3),2.**ev),self.ps['public'],grain=False)
            np.testing.assert_allclose(positive(scan,'public',self.v),
                  positive(scan,'public',self.v,legacy=True),atol=1e-12)

    def test_old_profile_and_negative_unchanged(self):
        scan=render(np.full((32,32,3),4.),self.ps['original'],seed=1)
        saved=scan.copy()
        np.testing.assert_array_equal(positive(scan,'original',self.v),
                                      positive(scan,'original',self.v,legacy=True))
        positive(scan,'public',self.v)
        np.testing.assert_array_equal(saved,scan)

    def test_colored_highlights_keep_channel_order(self):
        for rgb in ([3.,2.,4.],[2.,3.,4.],[4.,3.,2.],[4.,3.9,1.]):
            scan=render(np.array([[rgb]]),self.ps['public'],grain=False)
            c=positive(scan,'public',self.v)[0,0]
            self.assertEqual(np.argmax(rgb),np.argmax(c))
            self.assertGreater(np.ptp(c),.09)
