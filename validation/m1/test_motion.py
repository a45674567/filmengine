import unittest
import numpy as np
from plate import identify


class DeliveryTests(unittest.TestCase):
    def test_detect_order_change_despite_offset_and_gain(self):
        x = np.random.default_rng(5219).normal(size=(4, 16, 16))
        ids, matched, other = identify(x, x[[0, 2, 1, 3]] * 2 + 100)
        np.testing.assert_equal(ids, [0, 2, 1, 3])
        np.testing.assert_allclose(matched[[0, 3]], 1, atol=1e-6)
        np.testing.assert_allclose(other[[1, 2]], 1, atol=1e-6)

    def test_flat_frame_is_unidentifiable(self):
        x = np.ones((2, 16, 16))
        with self.assertRaises(ValueError):
            identify(x, x)


class SequenceTests(unittest.TestCase):
    def test_legal_range_and_excursions(self):
        from valvula import rgb
        data = np.array([[64, 512, 512], [940, 512, 512], [64, 64, 64]])
        result = rgb(data)
        np.testing.assert_allclose(result[:2], [[0]*3, [1023]*3])
        self.assertLess(result[2, 0], 0)

    def test_texture_suppresses_brightness(self):
        from valvula import texture_vectors
        x = np.random.default_rng(0).normal(size=(3, 2, 32, 32))
        steps = np.arange(6).reshape(3, 2, 1, 1)
        np.testing.assert_allclose(texture_vectors(x), texture_vectors(2*x + steps), atol=1e-7)

    def test_spatial_and_temporal_effects(self):
        from valvula import statistics
        rng = np.random.default_rng(21)
        x = rng.normal(size=(4, 1, 32, 32, 3))
        x[..., 2] = -x[..., 0]
        baseline, _ = statistics(x, 'numpy')
        other, _ = statistics(x + x[0] + np.arange(4)[:, None, None, None, None]*10, 'numpy')
        self.assertAlmostEqual(baseline[0]['rb'], -1.)
        self.assertAlmostEqual(baseline[0]['rms_R'], other[0]['rms_R'])
        self.assertGreater(other[0]['sd_of_means_R'], 10)

    def test_calibration_only_uses_neutrals(self):
        from valvula import score
        digital = np.arange(69.).reshape(23, 3)
        film = digital*2+1
        frames = np.stack([film, film+5])
        film[:18] = 0
        _, errors = score(digital, film, frames)
        np.testing.assert_allclose(errors, [0, 5], atol=1e-10)
