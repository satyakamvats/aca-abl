#!/usr/bin/env python3
"""Parse one ChampSim output into a stable, auditable CSV row."""
import argparse, csv, pathlib, re

FIELDS=["status","policy","config","suite","split","trace_id","ipc","llc_demand_misses","llc_demand_accesses","llc_mpki","prefetch_fill_count","useless_prefetch_evictions","raw_file","diagnostic"]
def first_float(text, patterns):
    for pat in patterns:
        m=re.search(pat,text,re.I|re.M)
        if m:
            try:return float(m.group(1))
            except ValueError: pass
    return None
def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--raw",required=True); ap.add_argument("--out",required=True); ap.add_argument("--policy",required=True); ap.add_argument("--config",required=True); ap.add_argument("--suite",required=True); ap.add_argument("--split",required=True); ap.add_argument("--trace-id",required=True); args=ap.parse_args()
    text=pathlib.Path(args.raw).read_text(errors="replace")
    ipc=first_float(text,[r"cumulative\s+IPC\s*:\s*([0-9]+(?:\.[0-9]+)?)",r"\bIPC\s*[:=]\s*([0-9]+(?:\.[0-9]+)?)"])
    pf=first_float(text,[r"P09_PREFETCH_FILL_COUNT\s+([0-9]+)"])
    useless=first_float(text,[r"P09_USELESS_PREFETCH_EVICTIONS\s+([0-9]+)"])
    misses=first_float(text,[r"LLC[^\n]*demand[^\n]*miss(?:es)?\s*[:=]\s*([0-9]+)"])
    accesses=first_float(text,[r"LLC[^\n]*demand[^\n]*access(?:es)?\s*[:=]\s*([0-9]+)"])
    mpki=(misses/accesses*1000) if misses is not None and accesses else None
    missing=[k for k,v in (("ipc",ipc),("prefetch_fill_count",pf),("useless_prefetch_evictions",useless)) if v is None]
    row={"status":"ok" if not missing else "partial","policy":args.policy,"config":args.config,"suite":args.suite,"split":args.split,"trace_id":args.trace_id,"ipc":ipc,"llc_demand_misses":misses,"llc_demand_accesses":accesses,"llc_mpki":mpki,"prefetch_fill_count":pf,"useless_prefetch_evictions":useless,"raw_file":str(pathlib.Path(args.raw).resolve()),"diagnostic":"missing="+','.join(missing) if missing else ""}
    out=pathlib.Path(args.out); out.parent.mkdir(parents=True,exist_ok=True); exists=out.exists()
    with out.open("a",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=FIELDS); 
        if not exists:w.writeheader()
        w.writerow(row)
    print(row)
if __name__ == "__main__": main()
