"""Small controls for the optional OpenCV checks. No downloads."""
import unittest
import numpy as np
from chart import localize
from register import score
from repeats import geometry


class GeometryTests(unittest.TestCase):
    def test_held_out_outliers_stay_in_report(self):
        p = np.indices((8, 8)).reshape(2, -1).T * 10. + 5.
        q = p.copy()
        held = (p//20).sum(axis=1) % 2 == 1
        p[held] += [3, 4]
        row = score('test', 'a', 'b', np.stack([p, q], 1), np.array([80, 80]), 1.)
        self.assertEqual(row['held'], 32)
        self.assertEqual(row['within_2px'], 0)
        self.assertAlmostEqual(row['p95_px'], 5.)
        self.assertAlmostEqual(row['median_px'], 5.)

    def test_no_matches(self):
        row = score('test', 'a', 'b', np.zeros((0, 2, 2)), np.array([80, 80]), 1.)
        self.assertEqual(row['status'], 'insufficient')
        self.assertEqual(row['median_px'], '')

    def test_weak_patch(self):
        image = np.zeros((400, 560, 3))
        for i in range(23):
            y, x = np.array(divmod(i, 6))*80 + 80
            image[y-36:y+36, x-36:x+36] = 300
        points = localize(image, (20, 120, 20, 80))
        self.assertEqual(points[-1]['min_step'], 0)
        self.assertTrue(all(r['min_step'] > 5 and r['clearance_px'] >= 18 for r in points[:-1]))

    def test_shift_rejection(self):
        image = np.zeros((410, 914, 3), dtype='uint16')
        image[40:365, 170:700] = 35000
        geometry(image, image+20)
        with self.assertRaises(ValueError):
            geometry(image, np.roll(image, 2, axis=1))
