import unittest
from engine.simulator import Bar
from engine.oracle import oracle
class OracleTests(unittest.TestCase):
    def test_known_path(self):
        bars=[Bar("1",100,101,90,100),Bar("2",80,81,70,80),Bar("3",110,120,109,110),Bar("4",100,101,99,100)]
        r=oracle(bars)
        self.assertEqual(r["cost"],40)
        q=0
        for t in r["trades"]:
            q+=t["shares"]
            self.assertTrue(100<=q<=500)
        self.assertEqual(q,100)
    def test_single(self):
        self.assertEqual(oracle([Bar("1",100,110,90,105)])["cost"],105)
