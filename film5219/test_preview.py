import importlib.util
import unittest

import numpy as np

from engine import ScannerLUT, render, _integrate
from nemo_preview import PROFILE, PATCH, load_model, patches, predict
from camera import ROOT


class ScannerAccelerationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.profile = dict(np.load(PROFILE))
        cls.lut = ScannerLUT(cls.profile)

    def test_density_error_and_grain_seed(self):
        x = next(patches(65, 1))
        for grain in (False, True):
            ref = render(x, self.profile, seed=12, grain=grain)
            approx = render(x, self.profile, seed=12, grain=grain, scanner_lut=self.lut)
            np.testing.assert_allclose(np.log10(ref), np.log10(approx), atol=.0005, rtol=0)
            repeated = render(x, self.profile, seed=12, grain=grain, scanner_lut=self.lut)
            np.testing.assert_array_equal(approx, repeated)

    def test_exact_fallback_outside_cube(self):
        lut = self.lut
        dyes = np.array([[[-1., .5, 0.], [1., 4., 1.]]])
        actual = lut.evaluate(dyes, lut.params)
        np.testing.assert_allclose(actual, _integrate(dyes, *lut.params), atol=1e-14)

    def test_incompatible_profile_is_rejected(self):
        altered = dict(self.profile, base=self.profile["base"]+.01)
        with self.assertRaises(ValueError):
            render(np.ones((4, 5, 3)), altered, scanner_lut=self.lut)


@unittest.skipUnless(importlib.util.find_spec("physicsnemo"), "optional PhysicsNeMo")
class OperatorTests(unittest.TestCase):
    def test_checkpoint_and_domain(self):
        model = load_model(ROOT.parent/"research/performance/physicsnemo/weights.npz")
        a = next(patches(8219, 1))
        result = predict(model, a)
        self.assertTrue(((result > 0) & (result <= 1)).all())
        np.testing.assert_array_equal(result, predict(model, a))
        for bad in (a[:PATCH-1], -a, np.full_like(a, np.inf), np.full_like(a, 257.)):
            with self.assertRaises(ValueError):
                predict(model, bad)

    def test_input_derivative(self):
        import torch
        model = load_model(ROOT.parent/"research/performance/physicsnemo/weights.npz")
        x = torch.ones((1,3,PATCH,PATCH), requires_grad=True)
        model(x).mean().backward()
        self.assertTrue(torch.isfinite(x.grad).all())
        self.assertGreater(float(x.grad.abs().max()), 0)
