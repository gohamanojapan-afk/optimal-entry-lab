import unittest
from engine.entry import entry_limit
from engine.simulator import Bar
class EntryTests(unittest.TestCase):
    def test_rules(self):
        h=[Bar("1",100,105,95,100),Bar("2",110,115,105,110)]
        expected={"E01":None,"E02":95,"E03":105,"E04":105,"E05":100,"E06":106.7,"E07":97.5,"E08":None}
        for m,v in expected.items():
            with self.subTest(m=m):
                got=entry_limit(m,h,110,1 if m=="E07" else .03)
                if v is None: self.assertIsNone(got)
                else: self.assertAlmostEqual(got,v)
