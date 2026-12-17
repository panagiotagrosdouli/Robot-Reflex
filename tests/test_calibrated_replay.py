import unittest
from robot_reflex.calibrated_replay import fit,evaluate
class TestCalibration(unittest.TestCase):
    def test_constant_offset(self):
        rows=[(i,[(1,0,0),(11,0,0),(-4,0,0)]) for i in range(40)]
        self.assertEqual(fit(rows),[0,10,-5])
        self.assertEqual(evaluate(rows,fit(rows))["calibrated_median"]["fault_rmse"],0)
