import unittest
from robot_reflex.robust import quarantine,benchmark
class TestAdvanced(unittest.TestCase):
    def test_quarantine_recovery(self):
        out=quarantine([(0,[9,0]),(0,[0,0]),(0,[0,0]),(0,[0,0])])
        self.assertIn(0,out[2][1])
        self.assertNotIn(0,out[3][1])
    def test_dropout(self):
        self.assertEqual(quarantine([(0,[None,0])])[0][1],(0,))
    def test_reproducibility(self):
        a=benchmark(2,20)
        self.assertEqual(a,benchmark(2,20))
        self.assertEqual(len(a["rows"]),10)
