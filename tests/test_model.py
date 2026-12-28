import math
import unittest
import numpy as np
from crane_shaping.model import Parameters, shaper, simulate


class ShaperTests(unittest.TestCase):
    def test_impulse_weights_and_delays(self):
        for kind in ("none", "zv", "zvd"):
            w, t = shaper(kind, math.pi, 0)
            self.assertAlmostEqual(sum(w), 1)
            self.assertTrue(np.all(w >= 0))
            self.assertTrue(np.all(np.diff(t) > 0))
        w, t = shaper("zvd", math.pi, 0)
        np.testing.assert_allclose(w, [0.25, 0.5, 0.25])
        np.testing.assert_allclose(t, [0, 1, 2])

    def test_modal_cancellation(self):
        omega, zeta = 3.2, 0.07
        pole = complex(-zeta*omega, omega*math.sqrt(1-zeta*zeta))
        for kind in ("zv", "zvd"):
            w, t = shaper(kind, omega, zeta)
            self.assertLess(abs(sum(w*np.exp(-pole*t))), 1e-12)

    def test_invalid_parameters(self):
        for kwargs in ({"length": 0}, {"damping": 1}, {"distance": 0.01}, {"gravity": float("nan")}):
            with self.assertRaises(ValueError):
                Parameters(**kwargs)
        with self.assertRaises(ValueError):
            shaper("unknown", 2, 0)

    def test_endpoint_and_rest(self):
        p = Parameters()
        for kind in ("none", "zv", "zvd"):
            r = simulate(p, kind)
            self.assertAlmostEqual(r["x"][-1], p.distance, places=9)
            self.assertAlmostEqual(r["velocity"][-1], 0, places=9)
            self.assertTrue(np.all(np.isfinite(r["angle"])))

    def test_shaping_reduces_nominal_residual(self):
        p = Parameters(acceleration=0.1)
        baseline = simulate(p)["residual"]
        for kind in ("zv", "zvd"):
            self.assertLess(simulate(p, kind)["residual"], baseline * 0.02)

    def test_zvd_more_robust_near_design(self):
        p = Parameters(acceleration=0.1)
        for actual_length in (0.95, 1.05):
            from dataclasses import replace
            actual = replace(p, length=actual_length)
            zv = simulate(actual, "zv", design_length=1)["residual"]
            zvd = simulate(actual, "zvd", design_length=1)["residual"]
            self.assertLess(zvd, zv)


if __name__ == "__main__":
    unittest.main()
