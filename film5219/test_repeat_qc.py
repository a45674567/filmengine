import unittest
import numpy as np
from repeat_qc import repeat_stats


class RepeatTests(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(11)
        self.x = rng.integers(500, 1500, (4, 3, 32, 32, 3), dtype=np.uint16)

    def test_independent_formula_and_pair_identity(self):
        s = repeat_stats(self.x, .25)
        centered = self.x-self.x.mean((2, 3), keepdims=True)
        expected = centered.var(axis=0, ddof=1).mean((0, 1, 2))
        np.testing.assert_allclose(s['covariance'].diagonal(), expected)
        np.testing.assert_allclose((s['pair_rms']**2).mean(0), expected)
        np.testing.assert_allclose(s['offsets'].sum(0), 0, atol=1e-10)

    def test_common_image_and_level_drift(self):
        ref = repeat_stats(self.x, .25)
        scene = self.x[0] + np.arange(4, dtype='uint16')[:, None, None, None, None]*100
        s = repeat_stats(self.x+scene, .5)
        np.testing.assert_allclose(s['covariance'], ref['covariance'])
        np.testing.assert_allclose(s['spectrum'], ref['spectrum']*4)
        np.testing.assert_allclose(s['frequency'], ref['frequency']/2)
        np.testing.assert_allclose(s['offsets'][:, 1]-ref['offsets'][:, 1], [-150, -50, 50, 150])

    def test_channel_correlation(self):
        self.x[..., 1] = 2000-self.x[..., 0]
        cov = repeat_stats(self.x, .1)['covariance']
        self.assertAlmostEqual(cov[0, 0], -cov[0, 1])

    def test_reject_invalid_inputs(self):
        for x in (self.x[:1], self.x[:, :, :-1], self.x.astype(float),
                  np.stack([self.x[0]]*2), self.x[:, :0]):
            with self.assertRaises(ValueError):
                repeat_stats(x, .2)
        for mm in (0, np.nan, -1):
            with self.assertRaises(ValueError):
                repeat_stats(self.x, mm)
        for rail in (0, 65535):
            self.x.flat[0] = rail
            with self.assertRaises(ValueError):
                repeat_stats(self.x, .2)
