"""Initial entry rules; reference bars must precede the decision."""
from statistics import mean, median
from math import floor
def entry_limit(method, history, reference, k=0.03):
    if method=="E01": return None
    if not history: raise ValueError("history required")
    c=[b.close for b in history]
    if method=="E02": return min(b.low for b in history)
    if method=="E03": return mean(c)
    if method=="E04": return median(c)
    if method=="E05": return sorted(c)[floor((len(c)-1)*.25)]
    if method=="E06": return reference*(1-k)
    if method=="E07":
        tr=[max(b.high-b.low,abs(b.high-history[i-1].close),abs(b.low-history[i-1].close)) if i else b.high-b.low for i,b in enumerate(history)]
        return reference-k*mean(tr[-14:])
    if method=="E08": return None if c[-1]>=mean(c) else median(c)
    raise ValueError("unsupported method")
