import unittest
from robot_reflex import estimate, trial
class TestAlgorithm(unittest.TestCase):
    def test_bias(self):
        r=trial()
        self.assertLess(r["gated"]["rmse"],r["ungated"]["rmse"])
    def test_missing(self):
        self.assertEqual(estimate([(1,[None,1])])[0][1],(0,))
    def test_determinism(self):
        self.assertEqual(trial(8),trial(8))
