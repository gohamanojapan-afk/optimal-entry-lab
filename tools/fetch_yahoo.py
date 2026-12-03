"""Local personal research only; check provider terms before use."""
import argparse, json, math
from pathlib import Path
from datetime import datetime, timezone
import yfinance as yf

SYMBOLS = ("8616","9107","8601","8707","8725","5832","1518","7246")
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--confirm-permitted-use",action="store_true")
    a=p.parse_args()
    if not a.confirm_permitted_use: p.error("Confirm provider terms permit your intended use")
    a.out.mkdir(parents=True,exist_ok=True)
    report=[]
    for code in SYMBOLS:
        for interval in ("1d","1h"):
            try:
                t=yf.Ticker(code+".T")
                df=t.history(start="2026-04-01",end="2026-06-20",interval=interval,auto_adjust=False,actions=True)
                if df.empty: raise ValueError("empty response")
                df=df.tz_convert("Asia/Tokyo")
                cols=["Open","High","Low","Close","Volume"]
                if not df.index.is_unique or not df.index.is_monotonic_increasing: raise ValueError("invalid timestamps")
                for o,h,l,c,v in df[cols].itertuples(index=False,name=None):
                    if not all(math.isfinite(x) for x in (o,h,l,c,v)) or not 0<l<=min(o,c)<=max(o,c)<=h or v<0: raise ValueError("invalid OHLCV")
                dates=set(df.index.strftime("%Y-%m-%d"))
                if not {"2026-06-02","2026-06-19"}<=dates or len([d for d in dates if d<"2026-06-02"])<20: raise ValueError("incomplete endpoints/reference")
                if "Stock Splits" in df and df["Stock Splits"].ne(0).any(): raise ValueError("split in window; manual review required")
                out=df[cols].copy()
                out.columns=[x.lower() for x in cols]
                out.index=out.index.strftime("%Y-%m-%d" if interval=="1d" else "%Y-%m-%dT%H:%M:%S%z")
                out.to_csv(a.out/f"{code}_{interval}.csv",index_label="date" if interval=="1d" else "timestamp")
                report.append(dict(code=code,interval=interval,rows=len(out),status="provisional",note="calendar completeness and subsequent split adjustments not verified"))
            except Exception as e:
                report.append(dict(code=code,interval=interval,status="failed",error=str(e)))
    (a.out/"manifest.json").write_text(json.dumps(dict(source="Yahoo Finance via yfinance",version=yf.__version__,retrieved=datetime.now(timezone.utc).isoformat(),results=report),indent=2),encoding="utf-8")
    print(json.dumps(report,indent=2))
    return int(any(r["status"]=="failed" for r in report))
if __name__=="__main__": raise SystemExit(main())
