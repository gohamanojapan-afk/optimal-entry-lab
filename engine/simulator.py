"""Conservative daily OHLC engine. Orders fixed before session; no same-day round trips."""
from dataclasses import dataclass
from math import isfinite
@dataclass(frozen=True)
class Bar:
    date: str
    open: float
    high: float
    low: float
    close: float

def simulate(bars, entry_limit=None, drop=.02, take=.03, max_shares=500, fee=0, rotate=True, entry_policy=None, rotation_policy=None, history=()):
    if not bars or max_shares not in (100,200,300,400,500) or not (0<drop<1 and take>0 and fee>=0):
        raise ValueError("invalid parameters")
    if entry_limit is not None and (not isfinite(entry_limit) or entry_limit<=0):
        raise ValueError("invalid entry limit")
    for i,b in enumerate(bars):
        if not all(isfinite(v) and v>0 for v in (b.open,b.high,b.low,b.close)) or not b.low<=min(b.open,b.close)<=max(b.open,b.close)<=b.high or (i and b.date<=bars[i-1].date):
            raise ValueError("invalid OHLC or dates")
    cash=0; core=False; extra=[]; trades=[]; peak=0; capital=0; high_equity=0; dd=0
    def trade(b,q,p):
        nonlocal cash,capital
        cash+=q*p+fee
        capital=max(capital,cash)
        trades.append(dict(date=b.date,shares=q,price=p))
    for i,b in enumerate(bars):
        last=i==len(bars)-1
        if not core:
            limit = entry_policy(i, tuple(history)+tuple(bars[:i])) if entry_policy else entry_limit
            if limit is None or b.low<=limit:
                trade(b,100,b.open if limit is None else min(b.open,limit)); core=True
            elif last:
                trade(b,100,b.close); core=True
        elif last:
            if extra: trade(b,-100*len(extra),b.close); extra=[]
        elif rotate and rotation_policy:
            side, target = rotation_policy(tuple(history)+tuple(bars[:i]), tuple(extra))
            if side=='sell' and extra and b.high>=target:
                trade(b,-100,max(b.open,target)); extra.pop(0)
            elif side=='buy' and 100*(1+len(extra))<max_shares and b.low<=target:
                p=min(b.open,target); trade(b,100,p); extra.append(p)
        elif rotate:
            # Sell-only session if extra inventory exists; buy-only otherwise or when no sell limit is touched.
            # To avoid ambiguous order sequencing, choose side before open using prior close.
            prev=bars[i-1].close
            if extra and prev>=min(extra):
                remain=[]
                for price in extra:
                    target=price*(1+take)
                    if b.high>=target: trade(b,-100,max(b.open,target))
                    else: remain.append(price)
                extra=remain
            elif 100*(1+len(extra))<max_shares:
                target=prev*(1-drop)
                if b.low<=target:
                    p=min(b.open,target); trade(b,100,p); extra.append(p)
        q=100*(int(core)+len(extra)); peak=max(peak,q)
        equity=q*b.close-cash; high_equity=max(high_equity,equity); dd=max(dd,high_equity-equity)
    assert q==100
    return dict(cost=cash/100,trades=trades,peak=peak,capital=capital,close_drawdown=dd)
