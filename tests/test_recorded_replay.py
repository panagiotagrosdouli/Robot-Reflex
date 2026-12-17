import unittest
from robot_reflex.recorded_replay import align,evaluate,read_csv
class TestRecordedReplay(unittest.TestCase):
    def test_alignment(self):
        times=[i*.02 for i in range(40)]
        values=[(1,2,3)]*40
        rows=align([(times,values),(times,values),(times,values)])
        self.assertEqual(len(rows),40)
        r=evaluate(rows)
        self.assertEqual(r["median"]["fault_rmse_vs_clean_median"],0)
        self.assertEqual(r["mean"]["fault_rmse_vs_clean_median"],10)
    def test_invalid_csv(self):
        with self.assertRaises(ValueError):read_csv(b"nan,2,3",3)
