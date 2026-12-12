#!/usr/bin/env python3
"""Select the fixed P09 trace subset without reading any performance result."""
import argparse, csv, hashlib, json, pathlib

RULE = "P09-trace-split-v1"
YEAR = "2026-27"
MAP = {"ai-ml": "AI-ML", "Graph": "Graph", "gtrace_v2": "Google", "SPEC17": "SPEC17"}

def rows_from_manifest(path):
    raw = pathlib.Path(path).read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    rows = []
    for line in raw.decode("utf-8", errors="replace").splitlines():
        if not line or line.startswith("#") or line.lower().startswith("path\t"):
            continue
        fields = line.split("\t")
        obj = fields[0].strip()
        if not obj:
            continue
        collection = obj.split("/", 1)[0]
        if collection in MAP:
            subsuite = obj.split("/", 2)[1] if collection == "Graph" and obj.count("/") >= 2 else ""
            key = hashlib.sha256(f"{RULE}|{YEAR}|{collection}|{obj}".encode()).hexdigest()
            rows.append({"path": obj, "collection": collection, "suite": MAP[collection], "subsuite": subsuite, "key": key})
    return digest, rows

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--per-suite", type=int, default=8)
    args = ap.parse_args()
    digest, rows = rows_from_manifest(args.manifest)
    selected = []
    for collection in MAP:
        group = sorted((r for r in rows if r["collection"] == collection), key=lambda r: r["key"])
        group = group[:args.per_suite]
        for pos, row in enumerate(group):
            row = dict(row)
            row["split"] = "train" if pos < min(5, len(group)) else "held_out"
            row["order"] = pos
            row["trace_id"] = pathlib.PurePosixPath(row["path"]).stem.replace(".champsimtrace", "")
            row["manifest_sha256"] = digest
            selected.append(row)
    if not selected:
        raise SystemExit("No supported P09 collections found in manifest; refusing to create a trace plan.")
    out = pathlib.Path(args.out); out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="", encoding="utf-8") as f:
        fields = ["trace_id", "path", "suite", "subsuite", "split", "order", "manifest_sha256"]
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader()
        w.writerows({k: row[k] for k in fields} for row in selected)
    print(json.dumps({"rule": RULE, "manifest_sha256": digest, "selected": len(selected), "by_suite": {s: sum(r["suite"] == s for r in selected) for s in MAP.values()}}, indent=2))

if __name__ == "__main__": main()
