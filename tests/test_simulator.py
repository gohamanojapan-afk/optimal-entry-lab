import unittest
from engine.simulator import Bar, simulate
class TestEngine(unittest.TestCase):
    def test_rotation(self):
        b=[Bar("1",100,101,99,100),Bar("2",97,98,95,97),Bar("3",100,105,99,104),Bar("4",104,105,103,104)]
        r=simulate(b)
        self.assertEqual(sum(t["shares"] for t in r["trades"]),100)
        self.assertEqual(r["peak"],200)
        self.assertAlmostEqual(r["cost"],97)
    def test_deadline(self):
        r=simulate([Bar("1",100,101,99,100)],entry_limit=90)
        self.assertEqual(r["cost"],100)
    def test_gap(self):
        r=simulate([Bar("1",90,100,89,95)],entry_limit=95)
        self.assertEqual(r["cost"],90)
    def test_invalid(self):
        with self.assertRaises(ValueError): simulate([Bar("1",100,90,80,100)])
if __name__=="__main__": unittest.main()
