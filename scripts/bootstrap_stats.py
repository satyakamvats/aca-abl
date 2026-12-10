#!/usr/bin/env python3
import argparse,csv,math,random,pathlib
from collections import defaultdict

def gmean(xs): return math.exp(sum(math.log(x) for x in xs)/len(xs)) if xs and all(x>0 for x in xs) else None
def ci(xs,seed=20261209,resamples=10000):
    if not xs:return None,None
    rng=random.Random(seed); vals=[]
    for _ in range(resamples): vals.append(gmean([xs[rng.randrange(len(xs))] for _ in xs]))
    vals.sort(); return vals[int(0.025*len(vals))],vals[int(0.975*len(vals))-1]
def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--metrics",default="results/metrics.csv"); ap.add_argument("--out",default="results/summary.csv"); args=ap.parse_args()
    rows=list(csv.DictReader(open(args.metrics,encoding="utf-8"))) if pathlib.Path(args.metrics).exists() else []
    baseline={}
    for r in rows:
        if r.get("status")=="ok" and r.get("policy")=="baseline" and r.get("ipc"):
            baseline[(r.get("config"),r.get("suite"),r.get("split"),r.get("trace_id"))]=float(r["ipc"])
    groups=defaultdict(list)
    for r in rows:
        if r.get("status")!="ok" or r.get("policy")=="baseline" or not r.get("ipc"):continue
        key=(r.get("policy"),r.get("config"),r.get("suite"),r.get("split")); b=baseline.get((r.get("config"),r.get("suite"),r.get("split"),r.get("trace_id")))
        if b and b>0:groups[key].append(float(r["ipc"])/b)
    fields=["policy","config","suite","split","trace_count","geomean_speedup","ci95_low","ci95_high","bootstrap_resamples","bootstrap_seed","status","claimable_gain"]
    out=pathlib.Path(args.out); out.parent.mkdir(parents=True,exist_ok=True)
    with out.open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
        for key,xs in sorted(groups.items()):
            lo,hi=ci(xs); gm=gmean(xs); w.writerow(dict(zip(fields,[*key,len(xs),gm,lo,hi,10000,20261209,"ok",bool(lo is not None and lo>1)])))
    print(f"wrote {out}; groups={len(groups)}")
if __name__=="__main__":main()
