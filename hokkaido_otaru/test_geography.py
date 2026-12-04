"""Protect meter scale, signed GSI elevations and terrain-conforming placement."""
import unittest
import numpy as np
from geography import project, unproject, decode_dem, HeightField

class GeographyTests(unittest.TestCase):
    def test_origin_and_east_north_axes(self):
        self.assertEqual(project(43.1977, 141.0018), (0.0, 0.0))
        x, y = project(43.1987, 141.0028)
        self.assertAlmostEqual(x, 81.153, delta=0.1)
        self.assertAlmostEqual(y, 110.54, places=5)
        self.assertAlmostEqual(unproject(x, y)[0], 43.1987, places=7)

    def test_gsi_signed_centimeters_and_sea_nodata(self):
        a = decode_dem(np.array([[[0, 2, 16], [255, 255, 156], [128, 0, 0]]], dtype=np.uint8))
        self.assertAlmostEqual(a[0, 0], 5.28)
        self.assertAlmostEqual(a[0, 1], -1.0)
        self.assertTrue(np.isnan(a[0, 2]))

    def test_slope_sampling_and_outside_clamp(self):
        # A surveyed plane rising east and north: halfway must be 15m.
        h = HeightField({'x0':0, 'y0':0, 'step':10, 'values':[[0,10],[20,30]]})
        self.assertEqual(h.at(5, 5), 15)
        self.assertEqual(h.at(-100, 100), 20)

if __name__ == '__main__': unittest.main()
