#!/usr/bin/env python3
"""Inspect a real checkout and report baseline facts without guessing."""
import argparse, hashlib, json, pathlib, re

def sha256(p):
    h=hashlib.sha256(); h.update(pathlib.Path(p).read_bytes()); return h.hexdigest()

def find_json(root, needle):
    return [p for p in pathlib.Path(root).rglob("*.json") if needle.lower() in p.name.lower()]

def walk(obj, path=""):
    if isinstance(obj, dict):
        for k,v in obj.items():
            p=f"{path}.{k}" if path else k
            yield p,k,v
            yield from walk(v,p)
    elif isinstance(obj, list):
        for i,v in enumerate(obj): yield from walk(v,f"{path}[{i}]")

def inspect_config(p):
    try: data=json.loads(pathlib.Path(p).read_text(encoding="utf-8"))
    except Exception as e: return {"path":str(p),"error":str(e)}
    hits=[]
    for path,k,v in walk(data):
        if k.lower() in {"replacement","prefetcher","size","ways","latency","sets"} or "llc" in path.lower():
            if isinstance(v,(str,int,float,bool)) or v is None: hits.append({"path":path,"value":v})
    return {"path":str(p),"sha256":sha256(p),"facts":hits}

def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--champsim",required=True); ap.add_argument("--dpc4",required=True); ap.add_argument("--out",default="logs/baseline_report.json"); args=ap.parse_args()
    report={"champsim":str(pathlib.Path(args.champsim).resolve()),"dpc4":str(pathlib.Path(args.dpc4).resolve()),"configs":{},"module_system":"pending_source_check"}
    for label, roots in (("fullBW",[args.champsim,args.dpc4]),("limitBW",[args.champsim,args.dpc4])):
        candidates=[]
        for root in roots: candidates += find_json(root,label)
        report["configs"][label]=[inspect_config(p) for p in sorted(set(candidates))]
    headers=list(pathlib.Path(args.champsim).rglob("modules.h"))+list(pathlib.Path(args.champsim).rglob("replacement.h"))
    text="\n".join(p.read_text(errors="ignore") for p in headers[:10])
    report["module_system"]="class-based" if "champsim::modules::replacement" in text else ("legacy-or-unresolved")
    pathlib.Path(args.out).parent.mkdir(parents=True,exist_ok=True); pathlib.Path(args.out).write_text(json.dumps(report,indent=2),encoding="utf-8")
    print(json.dumps(report,indent=2))

if __name__ == "__main__": main()
