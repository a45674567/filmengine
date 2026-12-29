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
