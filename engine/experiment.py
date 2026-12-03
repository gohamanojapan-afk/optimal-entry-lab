import csv, json, argparse
from datetime import date
from engine.simulator import Bar, simulate
from engine.entry import entry_limit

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
    results=[]
    for i in range(1,9):
        method=f"E{i:02}"
        limit=entry_limit(method,history,history[-1].close,1 if i==7 else .03)
        for rotate in (False,True):
            result=simulate(window,entry_limit=limit,rotate=rotate)
            results.append(dict(method=method,rotation=rotate,limit=limit,**result))
    return sorted(results,key=lambda r:r["cost"])

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("csv"); p.add_argument("--start",default="2026-06-02"); p.add_argument("--end",default="2026-06-19")
    a=p.parse_args()
    print(json.dumps(experiment(load(a.csv),a.start,a.end),ensure_ascii=False,indent=2))
