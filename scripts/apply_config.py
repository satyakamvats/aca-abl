#!/usr/bin/env python3
"""Copy a baseline JSON, select an LLC policy, and optionally create a fair stress cache."""
import argparse, json, pathlib

POLICIES={"baseline":"__VERIFY_BASELINE_POLICY__","lru":"p09_lru","srrip":"p09_srrip","ship":"p09_ship","pacman_m":"p09_pacman_m","pacman_h":"p09_pacman_h","pacman_hm":"p09_pacman_hm"}

def find_llc(obj, path=""):
    if isinstance(obj,dict):
        for k,v in obj.items():
            p=f"{path}.{k}" if path else k
            if k.lower() in {"llc","llc_cache","llc-c"} and isinstance(v,dict): yield p,v
            yield from find_llc(v,p)
    elif isinstance(obj,list):
        for i,v in enumerate(obj): yield from find_llc(v,f"{path}[{i}]")

def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--baseline",required=True); ap.add_argument("--policy",choices=POLICIES,required=True); ap.add_argument("--out",required=True); ap.add_argument("--stress",action="store_true"); ap.add_argument("--keep-prefetch",action="store_true"); ap.add_argument("--disable-prefetch",action="store_true", help="Use demand-only L1D/L2C for stable cross-trace policy comparisons."); args=ap.parse_args()
    data=json.loads(pathlib.Path(args.baseline).read_text(encoding="utf-8")); matches=list(find_llc(data))
    if len(matches)!=1: raise SystemExit(f"Expected exactly one LLC object; found {len(matches)}. Inspect the fork and adapt explicitly.")
    path,obj=matches[0]
    if args.policy=="baseline":
        if "replacement" not in obj: raise SystemExit("Baseline policy was not present in the actual LLC object; refusing to guess.")
    else: obj["replacement"]=POLICIES[args.policy]
    if args.stress:
        if not isinstance(data.get("L1D"), dict) or not isinstance(data.get("LLC"), dict):
            raise SystemExit("Stress mode requires L1D and LLC objects in the baseline configuration.")
        # These sizes are identical for every policy and intentionally make
        # the replacement decision visible in a compact, reproducible test.
        data["L1D"]["sets"], data["L1D"]["ways"] = 1, 1
        data["L2C"]["sets"], data["L2C"]["ways"] = 1, 1
        # DRRIP's built-in set-sampling logic requires at least 8 LLC sets.
        # Keep enough sets for DRRIP sampling, but use multiple ways so the
        # replacement algorithms have an actual victim choice to make.
        data["LLC"]["sets"], data["LLC"]["ways"] = 64, 4
        # Prefetching is disabled by default for the demand-only diagnostic.
        # A controlled PACMan test can explicitly retain the fixed prefetchers.
        if not getattr(args, "keep_prefetch", False):
            data["L1D"]["prefetcher"] = "no"
            data["L2C"]["prefetcher"] = "no"
    if args.disable_prefetch:
        if not isinstance(data.get("L1D"), dict) or not isinstance(data.get("L2C"), dict):
            raise SystemExit("--disable-prefetch requires L1D and L2C objects.")
        data["L1D"]["prefetcher"] = "no"
        data["L2C"]["prefetcher"] = "no"
    out=pathlib.Path(args.out); out.parent.mkdir(parents=True,exist_ok=True); out.write_text(json.dumps(data,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"out":str(out),"llc_path":path,"policy":obj.get("replacement")},indent=2))

if __name__ == "__main__": main()
