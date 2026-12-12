#!/usr/bin/env python3
"""Collect one auditable metrics row for every expected campaign job."""
import argparse
import csv
import pathlib
import re


POLICIES = ["baseline", "lru", "srrip", "ship", "pacman_m", "pacman_h", "pacman_hm"]
FIELDS = [
    "status", "policy", "config", "suite", "split", "trace_id", "trace_path",
    "ipc", "instructions", "cycles", "duration", "llc_demand_misses",
    "llc_demand_accesses", "llc_mpki", "prefetch_fill_count",
    "useless_prefetch_evictions", "raw_file", "diagnostic",
]


def safe(value):
    return re.sub(r"[^A-Za-z0-9_.-]+", "_", value)


def label(config, policy, suite, trace_id):
    return f"{safe(config)}_{policy}_{safe(suite)}_{safe(trace_id)}"


def parse(path):
    if not path.exists():
        return {"status": "missing", "diagnostic": "log missing"}
    text = path.read_text(encoding="utf-8", errors="replace")
    complete = "ChampSim completed all CPUs" in text
    sim = re.findall(
        r"CPU 0 cumulative IPC:\s*([0-9.]+) instructions:\s*(\d+) cycles:\s*(\d+)", text
    )
    duration = re.findall(r"Simulation time:\s*([^)]*)", text)
    llc = re.search(
        r"cpu0->LLC TOTAL\s+ACCESS:\s*(\d+)\s+HIT:\s*(\d+)\s+MISS:\s*(\d+)", text
    )
    fills = re.findall(r"P09_PREFETCH_FILL_COUNT\s+(\d+)", text)
    useless = re.findall(r"P09_USELESS_PREFETCH_EVICTIONS\s+(\d+)", text)
    if not sim:
        return {"status": "failed" if not complete else "partial", "diagnostic": "completion metrics missing"}
    ipc, instructions, cycles = sim[-1]
    accesses = int(llc.group(1)) if llc else ""
    misses = int(llc.group(3)) if llc else ""
    mpki = (misses / accesses * 1000) if accesses else (0.0 if llc else "")
    return {
        "status": "ok" if complete else "partial",
        "ipc": float(ipc), "instructions": int(instructions), "cycles": int(cycles),
        "duration": duration[-1].strip() if duration else "",
        "llc_demand_misses": misses, "llc_demand_accesses": accesses,
        "llc_mpki": mpki, "prefetch_fill_count": int(fills[-1]) if fills else 0,
        "useless_prefetch_evictions": int(useless[-1]) if useless else 0,
        "diagnostic": "" if complete else "ChampSim completion marker missing",
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--plan", required=True)
    ap.add_argument("--configs", required=True, help="Comma-separated configuration names")
    ap.add_argument("--runs-dir", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    runs = pathlib.Path(args.runs_dir)
    rows = list(csv.DictReader(open(args.plan, encoding="utf-8", newline="")))
    configs = [x.strip() for x in args.configs.split(",") if x.strip()]
    output = []
    for config in configs:
        for row in rows:
            for policy in POLICIES:
                stem = label(config, policy, row["suite"], row["trace_id"])
                values = parse(runs / f"{stem}.log")
                output.append({
                    "status": values.get("status", "missing"), "policy": policy,
                    "config": config, "suite": row["suite"], "split": row["split"],
                    "trace_id": row["trace_id"], "trace_path": row["path"],
                    "ipc": values.get("ipc", ""), "instructions": values.get("instructions", ""),
                    "cycles": values.get("cycles", ""), "duration": values.get("duration", ""),
                    "llc_demand_misses": values.get("llc_demand_misses", ""),
                    "llc_demand_accesses": values.get("llc_demand_accesses", ""),
                    "llc_mpki": values.get("llc_mpki", ""),
                    "prefetch_fill_count": values.get("prefetch_fill_count", ""),
                    "useless_prefetch_evictions": values.get("useless_prefetch_evictions", ""),
                    "raw_file": str((runs / f"{stem}.log").resolve()),
                    "diagnostic": values.get("diagnostic", ""),
                })
    out = pathlib.Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(output)
    counts = {}
    for row in output:
        counts[row["status"]] = counts.get(row["status"], 0) + 1
    print({"expected": len(output), "counts": counts, "output": str(out)})
    if counts.get("ok", 0) != len(output):
        raise SystemExit("Campaign is incomplete; metrics.csv was written for diagnosis but is not claimable.")


if __name__ == "__main__":
    main()
