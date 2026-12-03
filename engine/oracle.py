"""Hindsight benchmark: one directional trade per session, perfect low/high fills.
Not an executable strategy. Final session uses close only for liquidation.
"""
def oracle(bars,max_shares=500,fee=0):
    if not bars or max_shares not in (100,200,300,400,500) or fee<0:
        raise ValueError("invalid parameters")
    cap=max_shares//100
    states={0:(0,[])}
    for i,b in enumerate(bars):
        nxt={}
        last=i==len(bars)-1
        for q,(cost,path) in states.items():
            targets=[1] if last else ([0,1] if q==0 else range(1,cap+1))
            for n in targets:
                if not last and n>q+1: continue
                if not last and n<q-1: continue
                delta=n-q
                price=(b.close if last else b.low if delta>0 else b.high)
                value=cost+delta*100*price+(fee if delta else 0)
                trade=path+([dict(date=b.date,shares=delta*100,price=price)] if delta else [])
                if n not in nxt or value<nxt[n][0]: nxt[n]=(value,trade)
        states=nxt
    cost,trades=states[1]
    return dict(cost=cost/100,trades=trades)
