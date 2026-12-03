"""Hourly OHLC research: daily reference frozen before selection; one side per bar."""
import csv
from datetime import datetime
from engine.simulator import Bar,simulate
from engine.policies import entry_policy,rotation_policy
from engine.oracle import oracle

def load_hourly(path):
    with open(path,encoding="utf-8-sig",newline="") as f:
        bars=[]
        for row in csv.DictReader(f):
            t=datetime.fromisoformat(row["timestamp"])
            if t.utcoffset() is None or t.utcoffset().total_seconds()!=32400:
                raise ValueError("JST timestamps required")
            bars.append(Bar(t.isoformat(),*[float(row[k]) for k in ("open","high","low","close")]))
    if any(a.date>=b.date for a,b in zip(bars,bars[1:])): raise ValueError("unordered timestamps")
    return bars

def compare(daily,hourly,start="2026-06-02",end="2026-06-19"):
    history=[b for b in daily if b.date<start][-20:]
    window=[b for b in hourly if start<=b.date[:10]<=end]
    expected={b.date for b in daily if start<=b.date<=end}
    if len(history)!=20 or not window or {b.date[:10] for b in window}!=expected or start not in expected or end not in expected:
        raise ValueError("incomplete reference or session coverage")
    benchmark=oracle(window)["cost"]
    results=[]
    for i in range(1,11):
        e=f"E{i:02}"
        for j in range(11):
            r=f"R{j:02}"
            # Entry uses daily reference; rotation uses completed hourly bars only.
            ep=entry_policy(e,history,len(window))
            rp=rotation_policy(r)
            result=simulate(window,history=history,entry_policy=ep,
                rotation_policy=lambda h,x: rp(h[len(history):],x))
            results.append(dict(method=e,rotation=r,oracle_cost=benchmark,oracle_gap=result["cost"]-benchmark,**result))
    return sorted(results,key=lambda x:x["cost"])
