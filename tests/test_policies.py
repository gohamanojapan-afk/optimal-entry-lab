import unittest
from datetime import date,timedelta
from engine.simulator import Bar,simulate
from engine.policies import entry_policy,rotation_policy
class PolicyTests(unittest.TestCase):
    def test_matrix(self):
        prices=[100,98,95,101,94,90,99,105,96,110]*4
        bars=[Bar((date(2026,1,1)+timedelta(days=i)).isoformat(),p,p+2,p-2,p) for i,p in enumerate(prices)]
        h,w=bars[:20],bars[20:]
        for i in range(1,11):
            for j in range(11):
                with self.subTest(entry=i,rotation=j):
                    r=simulate(w,history=h,entry_policy=entry_policy(f"E{i:02}",h,len(w)),rotation_policy=rotation_policy(f"R{j:02}"))
                    q=0
                    for t in r["trades"]:
                        q+=t["shares"]
                        self.assertTrue(100<=q<=500)
                    self.assertEqual(q,100)
                    self.assertAlmostEqual(r["cost"],sum(t["shares"]*t["price"] for t in r["trades"])/100)
