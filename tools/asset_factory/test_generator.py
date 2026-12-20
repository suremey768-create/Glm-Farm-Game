"""Lightweight structural tests for the first plot generator."""
import unittest

import numpy as np

from generate_plot import FOOTPRINT, build_plot


class PlotGeneratorTests(unittest.TestCase):
    def test_seed_is_deterministic(self):
        first = build_plot(seed=19)
        second = build_plot(seed=19)
        self.assertEqual(set(first.geometry), set(second.geometry))
        for name in first.geometry:
            np.testing.assert_allclose(first.geometry[name].vertices, second.geometry[name].vertices)

    def test_expected_components_exist(self):
        scene = build_plot(seed=3)
        names = set(scene.geometry)
        self.assertIn("sculpted_soil_surface", names)
        self.assertIn("soil_body", names)
        self.assertIn("frame_front", names)
        self.assertIn("frame_back", names)
        self.assertGreaterEqual(len(names), 25)

    def test_footprint_contract(self):
        self.assertEqual(FOOTPRINT, 2.4)
        scene = build_plot(seed=5)
        bounds = scene.bounds
        self.assertLessEqual(float(bounds[1][0] - bounds[0][0]), FOOTPRINT + 0.001)
        self.assertLessEqual(float(bounds[1][2] - bounds[0][2]), FOOTPRINT + 0.001)


if __name__ == "__main__":
    unittest.main()
