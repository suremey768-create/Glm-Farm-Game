"""Structural tests for the WorldForge Level 1 plot generator."""
import unittest

import numpy as np

from generate_plot import FOOTPRINT, GENERATOR_VERSION, build_plot


class PlotGeneratorTests(unittest.TestCase):
    def test_seed_is_deterministic(self):
        first = build_plot(seed=19)
        second = build_plot(seed=19)
        self.assertEqual(set(first.geometry), set(second.geometry))
        for name in first.geometry:
            np.testing.assert_allclose(first.geometry[name].vertices, second.geometry[name].vertices)

    def test_level_one_components_exist(self):
        scene = build_plot(seed=3)
        names = set(scene.geometry)
        self.assertIn("cultivated_soil_ridges_and_furrows", names)
        self.assertIn("soil_volume", names)
        self.assertIn("front_retaining_beam", names)
        self.assertIn("back_retaining_beam", names)
        self.assertIn("corner_post_-1_-1", names)
        self.assertGreaterEqual(len(names), 18)

    def test_footprint_and_level_contract(self):
        self.assertEqual(FOOTPRINT, 2.4)
        self.assertEqual(GENERATOR_VERSION, "0.3.0")
        scene = build_plot(seed=5)
        bounds = scene.bounds
        self.assertLessEqual(float(bounds[1][0] - bounds[0][0]), FOOTPRINT + 0.001)
        self.assertLessEqual(float(bounds[1][2] - bounds[0][2]), FOOTPRINT + 0.001)
        self.assertEqual(scene.metadata["level"], 1)
        self.assertEqual(scene.metadata["footprint"], [2.4, 2.4])
        self.assertFalse(scene.metadata["contains_crop_or_environmental_dressing"])

    def test_geometry_is_finite(self):
        scene = build_plot(seed=11)
        for geometry in scene.geometry.values():
            self.assertTrue(np.isfinite(geometry.vertices).all())
            self.assertTrue(np.isfinite(geometry.faces).all())

    def test_no_crop_or_environmental_meshes(self):
        scene = build_plot(seed=13)
        names = set(scene.geometry)
        self.assertFalse(any(name.startswith(("sprout", "grass", "rock", "crop")) for name in names))


if __name__ == "__main__":
    unittest.main()
