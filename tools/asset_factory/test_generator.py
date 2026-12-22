"""Structural tests for the WorldForge Level 1 plot generator."""
import unittest
import numpy as np
from generate_plot import FOOTPRINT, GENERATOR_VERSION, build_plot

class PlotGeneratorTests(unittest.TestCase):
    def test_seed_is_deterministic(self):
        a,b=build_plot(19),build_plot(19)
        self.assertEqual(set(a.geometry),set(b.geometry))
        for name in a.geometry: np.testing.assert_allclose(a.geometry[name].vertices,b.geometry[name].vertices)

    def test_new_board_construction_exists(self):
        names=set(build_plot(3).geometry)
        for name in ("soil_volume","cultivated_soil_ridges_and_furrows",
                     "corner_upright_-1_-1","front_wall_board_course_1",
                     "front_wall_board_course_3","base_skid_front",
                     "corner_brace_frontback_-1_-1"):
            self.assertIn(name,names)

    def test_footprint_and_level_contract(self):
        self.assertEqual(FOOTPRINT,2.4); self.assertEqual(GENERATOR_VERSION,"0.4.1")
        scene=build_plot(5); bounds=scene.bounds
        self.assertLessEqual(float(bounds[1][0]-bounds[0][0]),FOOTPRINT+.001)
        self.assertLessEqual(float(bounds[1][2]-bounds[0][2]),FOOTPRINT+.001)
        self.assertEqual(scene.metadata["level"],1)
        self.assertEqual(scene.metadata["footprint"],[2.4,2.4])
        self.assertFalse(scene.metadata["contains_crop_or_environmental_dressing"])

    def test_geometry_is_finite(self):
        for mesh in build_plot(11).geometry.values():
            self.assertTrue(np.isfinite(mesh.vertices).all())
            self.assertTrue(np.isfinite(mesh.faces).all())

    def test_no_crop_or_environment_meshes(self):
        names=set(build_plot(13).geometry)
        forbidden=("sprout","grass","rock","crop","flower","plant")
        self.assertFalse(any(n.startswith(forbidden) for n in names))

if __name__=="__main__": unittest.main()
