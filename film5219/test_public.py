import unittest
import numpy as np
from engine import render
from develop import profiles, viewer, positive, gamut
from camera import ROOT, projection

class PublicProfileTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ps=profiles()
        cls.p=cls.ps['public']
    def test_original_regression(self):
        x=np.random.default_rng(21).random((64,48,3))
        with np.load(ROOT/'regression.npz') as v1:
            np.testing.assert_allclose(render(x,self.ps['original'],seed=54),v1['old'],atol=1e-10)
    def test_spectral_neutral(self):
        flat=np.ones((16,16,3))
        ref=render(flat,self.p,grain=False)
        for n in [31,61]:
            nm=np.linspace(400,700,n)
            lamp=nm**-5/np.expm1(1.4387769e7/(3200*nm))
            got=render(np.broadcast_to(lamp/lamp.max(),(16,16,n)),self.p,grain=False)
            np.testing.assert_allclose(got,ref,atol=1.e-10)
    def test_tone(self):
        gray=np.tile(np.geomspace(2.**-10,2.**10,512)[None,:,None],(4,1,3))
        a=render(gray,self.p,grain=False)
        self.assertTrue((a>0).all() and (a<=1).all() and (np.diff(a,axis=1)<=1.e-10).all())
    def test_grain(self):
        x=np.ones((64,64,3))
        a=render(x,self.p,seed=19)
        np.testing.assert_array_equal(a,render(x,self.p,seed=19))
        self.assertFalse(np.array_equal(a,render(x,self.p,seed=20)))
        self.assertGreater(a.std((0,1)).min(),0.)
    def test_neutral_view(self):
        for k in (5500,3200):
            v=viewer(self.ps,np.eye(3),k)
            np.testing.assert_allclose(np.ones(3)@projection(k),1)
            for key,p in self.ps.items():
                gray=render(np.ones((12,12,3)),p,grain=False)
                np.testing.assert_allclose(positive(gray,key,v),.18,atol=1.e-9)
    def test_incompatible_grid(self):
        with self.assertRaises(ValueError):render(np.ones((10,10,61)),self.ps['original'])
        with self.assertRaises(ValueError):render(np.ones((4,4,3)),dict(self.p,pitch_um=12.))
    def test_gamut(self):
        a=gamut(np.random.default_rng(24).normal(size=(24,24,3)))
        self.assertTrue(a.min()>-1.e-8 and a.max()<1+1.e-8)

if __name__=='__main__':unittest.main()
