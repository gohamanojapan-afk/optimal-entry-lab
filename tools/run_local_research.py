import argparse,json
from pathlib import Path
from engine.experiment import load,experiment
def main():
    p=argparse.ArgumentParser()
    p.add_argument("directory",type=Path)
    p.add_argument("--start",default="2026-06-02")
    a=p.parse_args()
    results={}
    for code in ("8616","9107","8601","8707","8725","5832","1518","7246"):
        f=a.directory/f"{code}_1d.csv"
        if f.exists(): results[code]=experiment(load(f),start=a.start)
    (a.directory/"research_results.json").write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding="utf-8")
    print("Completed combinations:",sum(map(len,results.values())))
if __name__=="__main__": main()
