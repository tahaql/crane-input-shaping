import unittest
import numpy as np
from crane_shaping.model import Parameters
from crane_shaping.feedback import simulate_servo


class ServoTests(unittest.TestCase):
    def test_servo_tracks_and_stays_finite(self):
        for kind in ("none", "zvd"):
            r = simulate_servo(Parameters(), kind)
            self.assertTrue(np.all(np.isfinite(r["angle"])))
            self.assertLess(abs(r["x"][-1] - 1), 0.01)
            self.assertLessEqual(np.max(abs(r["accel"])), 2.00001)

    def test_invalid_servo_settings(self):
        with self.assertRaises(ValueError):
            simulate_servo(Parameters(), lag=0)


if __name__ == "__main__":
    unittest.main()
