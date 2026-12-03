"""Experimental causal policies; all observations precede the execution session."""
from statistics import mean
from engine.entry import entry_limit

def entry_policy(method, history, sessions, drop=.03):
    ref=history[-1].close
    if method=="E09":
        return lambda i,h: ref*(1-drop+drop*i/max(1,sessions-1))
    if method=="E10":
        def rebound(i,h):
            observed=h[len(history):]
            if observed and observed[-1].close>=min(b.low for b in observed)*(1+drop): return None
            return 0
        return rebound
    limit=entry_limit(method,history,ref,1 if method=="E07" else drop)
    return lambda i,h: limit

def rotation_policy(method, drop=.02, take=.03):
    def policy(h,extra):
        if method=="R00" or not h: return "hold",0
        p=h[-1].close
        avg=mean(b.close for b in h[-5:])
        low=min(b.low for b in h[-5:])
        atr=mean(b.high-b.low for b in h[-14:])
        buy=p*(1-drop); sell=extra[0]*(1+take) if extra else 0
        if method=="R01": buy=p-10; sell=extra[0]+10 if extra else 0
        elif method=="R03": buy=p-atr; sell=extra[0]+atr if extra else 0
        elif method=="R04": buy=min(buy,avg*(1-drop)); sell=max(sell,avg)
        elif method=="R05": buy=low*(1-drop)
        elif method=="R06":
            if p<low*(1+drop): return "hold",0
        elif method=="R07": buy=min(buy,extra[-1]*(1-drop)) if extra else buy
        elif method=="R08":
            if p<avg and not extra: return "hold",0
        elif method=="R09":
            if extra: return "sell",max(0,p*(1-drop))
        elif method=="R10": buy=min(buy,p-atr); sell=max(sell,avg)
        elif method!="R02": raise ValueError(method)
        if extra and p>=extra[0]: return "sell",sell
        return "buy",max(0,buy)
    return policy
