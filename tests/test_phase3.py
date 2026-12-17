import unittest
from robot_reflex.consensus import consensus,benchmark
class TestPhase3(unittest.TestCase):
    def test_isolation(self):
        self.assertEqual(consensus([(0,[0,0.1,10])])[0][1],(2,))
    def test_no_consensus(self):
        self.assertEqual(consensus([(1,[None,None,10])])[0],(1.,(0,1,2)))
    def test_common_mode_limitation(self):
        self.assertEqual(consensus([(0,[5,5,5])])[0][1],())
    def test_repeat(self):
        self.assertEqual(benchmark(2,30),benchmark(2,30))
