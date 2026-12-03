import unittest
from datetime import date,timedelta
from engine.simulator import Bar
from engine.intraday import compare
class HourlyTests(unittest.TestCase):
    def test_matrix(self):
        h=[Bar((date(2026,5,1)+timedelta(days=i)).isoformat(),100,105,95,100) for i in range(20)]
        d=h+[Bar("2026-06-02",100,110,90,100),Bar("2026-06-19",100,110,90,100)]
        w=[Bar(day+"T"+hour+":00:00+09:00",100,110,90,100) for day in ("2026-06-02","2026-06-19") for hour in ("09","10","13","14")]
        result=compare(d,w)
        self.assertEqual(len(result),110)
        for r in result:
            self.assertEqual(sum(t["shares"] for t in r["trades"]),100)
            self.assertGreaterEqual(r["oracle_gap"],-1e-8)
        with self.assertRaises(ValueError): compare(d,w[:4])
