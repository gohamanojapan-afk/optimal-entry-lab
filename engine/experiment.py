import csv, json, argparse
from datetime import date
from engine.simulator import Bar, simulate
from engine.oracle import oracle
from engine.policies import entry_policy, rotation_policy

def load(path):
    with open(path,encoding="utf-8-sig",newline="") as f:
        bars=[Bar(row["date"],*[float(row[k]) for k in ("open","high","low","close")]) for row in csv.DictReader(f)]
    for b in bars: date.fromisoformat(b.date)
    if any(a.date>=b.date for a,b in zip(bars,bars[1:])): raise ValueError("dates must increase")
    return bars

def experiment(bars,start="2026-06-02",end="2026-06-19"):
    history=[b for b in bars if b.date<start][-20:]
    window=[b for b in bars if start<=b.date<=end]
    if not history or not window or window[-1].date!=end: raise ValueError("incomplete window")
    benchmark=oracle(window)['cost']
    results=[]
    for i in range(1,11):
        method=f"E{i:02}"
        for j in range(11):
            rotation=f"R{j:02}"
            result=simulate(window,history=history,entry_policy=entry_policy(method,history,len(window)),rotation_policy=rotation_policy(rotation))
            results.append(dict(method=method,rotation=rotation,oracle_cost=benchmark,oracle_gap=result['cost']-benchmark,**result))
    return sorted(results,key=lambda r:r["cost"])

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("csv"); p.add_argument("--start",default="2026-06-02"); p.add_argument("--end",default="2026-06-19")
    a=p.parse_args()
    print(json.dumps(experiment(load(a.csv),a.start,a.end),ensure_ascii=False,indent=2))
