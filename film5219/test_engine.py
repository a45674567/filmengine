import unittest
import numpy as np
from engine import TUNGSTEN,render,spatial
from demo import inputs,calibrate

class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m=inputs()
        cls.p=calibrate(cls.m)

    def test_psf(self):
        impulse=np.zeros_like(self.m['psf'])
        impulse[80,80]=1
        np.testing.assert_allclose(spatial(impulse,self.p['weights'],8),self.m['psf'],atol=1e-12)

    def test_scale(self):
        a=np.full((33,45,3),2.)
        expected=render(a,self.p,grain=False)
        np.testing.assert_allclose(expected,render(a/2,self.p,grain=False,ev=1))
        np.testing.assert_allclose(expected,render(a[:,:,0,None]*TUNGSTEN,self.p,grain=False))

    def test_monotonic(self):
        y=np.array([render(np.full((5,5,3),2.**ev),self.p,grain=False)[2,2]
                    for ev in range(-8,9)])
        self.assertTrue(np.all(np.diff(y,axis=0)<0))

    def test_seeds(self):
        a=np.ones((63,101,3))
        np.testing.assert_array_equal(render(a,self.p),render(a,self.p))
        self.assertFalse(np.array_equal(render(a,self.p),render(a,self.p,seed=2)))

    def test_grain_recovery_at_flat(self):
        from engine import scanner_grain
        flat=self.m['flat_pairs'][1,0]
        out=scanner_grain(np.full_like(flat,flat.mean()),self.p,777)
        def stats(a):
            x=-np.log10(a.reshape(-1,3))
            return x.std(0),np.corrcoef(x.T)
        s,c=stats(flat)
        t,b=stats(out)
        np.testing.assert_allclose(s,t,rtol=.04)
        np.testing.assert_allclose(c,b,atol=.04)
        np.testing.assert_allclose(self.p['noise'],1e-5,rtol=.03)

    def test_reject_invalid(self):
        with self.assertRaises(ValueError):
            render(-np.ones((32,32,3)),self.p)

if __name__=='__main__':
    unittest.main()
