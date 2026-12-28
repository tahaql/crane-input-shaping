import unittest
from crane_shaping.model import Parameters
from crane_shaping.optimize import search


class OptimizationTests(unittest.TestCase):
    def test_grid_includes_nominal_and_is_sorted(self):
        rows = search(Parameters(), "zvd", uncertainty=0.05, points=3, candidates=3)
        self.assertTrue(any(abs(r["design_length_m"]-1) < 1e-12 for r in rows))
        self.assertEqual([r["score_rad"] for r in rows],
                         sorted(r["score_rad"] for r in rows))

    def test_invalid_uncertainty(self):
        with self.assertRaises(ValueError):
            search(Parameters(), "zv", uncertainty=1)


if __name__ == "__main__":
    unittest.main()
