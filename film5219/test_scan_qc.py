import importlib.util
import unittest

import numpy as np

from scan_qc import analyze, components, density, fixture, radial


class ScannerTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs, cls.truth, cls.noise = fixture()

    def test_recovers_known_components(self):
        rows, _ = analyze(**self.inputs, backend="numpy")
        rms = np.array([r["scanner_rms_D"] for r in rows]).reshape(3, 3)
        film = np.array([r["film_variance_D2"] for r in rows]).reshape(3, 3)
        truth = self.truth - self.truth.mean((2, 3), keepdims=True)
        np.testing.assert_allclose(rms, np.tile(self.noise, (3, 1)), rtol=.02)
        np.testing.assert_allclose(film, truth.var(1, ddof=1).mean((1, 2)), rtol=.01)

    def test_noiseless_rescans_and_fixed_pattern(self):
        rng = np.random.default_rng(7)
        frame = rng.normal(size=(16, 16, 3))
        scans = np.broadcast_to(frame, (4, 3, 16, 16, 3))
        _, bands, scalars = components(scans, "numpy")
        for v in (*bands, *scalars):
            np.testing.assert_allclose(v, 0, atol=1e-25)

    def test_unresolved_variance_stays_signed(self):
        frame = np.random.default_rng(3).normal(size=(16, 16, 3))
        scans = np.broadcast_to([frame, -frame], (4, 2, 16, 16, 3))
        _, _, (scanner, film) = components(scans, "numpy")
        np.testing.assert_allclose(film, -scanner/2)
        self.assertTrue((film < 0).all())

    def test_invalid_inputs(self):
        scans = self.inputs["scans"]
        for bad in (scans[:, :1], scans[:, :, :1], scans[..., :-1, :],
                    np.full_like(scans, np.nan), scans*0, scans*1000):
            with self.assertRaises(ValueError):
                analyze(**{**self.inputs, "scans": bad}, backend="numpy")
        with self.assertRaises(ValueError):
            density(scans, self.inputs["dark"], self.inputs["dark"], 65535)

    @unittest.skipUnless(importlib.util.find_spec("physicsnemo"), "optional PhysicsNeMo")
    def test_nvidia_spectra_match_independent_fft(self):
        for n in (32, 64, 128):
            data = np.random.default_rng(n).normal(size=(4, 3, n, n))
            for a, b in zip(radial(data, "numpy"), radial(data, "physicsnemo")):
                np.testing.assert_allclose(a, b, rtol=2e-6)
