#!/usr/bin/env python3
"""Generate a dependency-free HTML report from ChampSim text logs."""
import argparse
import html
import pathlib
import re


def parse_log(path):
    text = path.read_text(encoding="utf-8", errors="replace")
    sim = re.findall(r"CPU 0 cumulative IPC:\s*([0-9.]+) instructions:\s*(\d+) cycles:\s*(\d+)", text)
    trace = re.findall(r"CPU 0 runs (.+)", text)
    fills = re.findall(r"P09_PREFETCH_FILL_COUNT\s+(\d+)", text)
    useless = re.findall(r"P09_USELESS_PREFETCH_EVICTIONS\s+(\d+)", text)
    duration = re.findall(r"Simulation time:\s*([^\)]+)", text)
    ipc, instructions, cycles = sim[-1] if sim else ("—", "—", "—")
    def cache_stats(name):
        pattern = rf"cpu0->{name} TOTAL\s+ACCESS:\s+(\d+)\s+HIT:\s+(\d+)\s+MISS:\s+(\d+)"
        match = re.search(pattern, text)
        return tuple(map(int, match.groups())) if match else (None, None, None)

    l1d_access, l1d_hit, l1d_miss = cache_stats("cpu0_L1D")
    llc_access, llc_hit, llc_miss = cache_stats("LLC")
    policy_names = {"baseline": "Baseline (DRRIP)", "lru": "LRU", "srrip": "SRRIP", "ship": "SHiP", "pacman_m": "PACMan-M", "pacman_h": "PACMan-H", "pacman_hm": "PACMan-HM"}
    policy = path.stem
    workload = path.stem
    for policy_key in sorted(policy_names, key=len, reverse=True):
        prefix = policy_key + "_"
        if path.stem.startswith(prefix):
            policy = policy_names[policy_key]
            workload = path.stem[len(prefix):]
            break
    workload = workload.replace(".champsimtrace", "").replace("_", " ")
    return {"label": path.stem, "policy": policy, "workload": workload,
            "status": "COMPLETED" if "ChampSim completed all CPUs" in text else "CHECK LOG",
            "trace": trace[-1] if trace else "not found", "ipc": float(ipc) if ipc != "—" else None,
            "ipc_text": ipc, "instructions": instructions, "cycles": cycles,
            "fills": fills[-1] if fills else "—", "useless": useless[-1] if useless else "—",
            "l1d_miss": l1d_miss if l1d_miss is not None else "—", "llc_miss": llc_miss if llc_miss is not None else "—",
            "time": duration[-1].strip() if duration else "—", "tail": text[-5000:]}


def report(logs):
    valid = [x for x in logs if x["ipc"] is not None]
    maximum = max((x["ipc"] for x in valid), default=1.0)
    baseline_ipc = next((x["ipc"] for x in valid if x["policy"].startswith("Baseline")), None)
    bars = "".join(
        f'<div class="barrow"><span title="{html.escape(x["label"])}">{html.escape(x["policy"])}</span><div class="bar" style="width:{max(3, x["ipc"] / maximum * 100):.1f}%"></div><b>{x["ipc_text"]}</b><em>{((x["ipc"] / baseline_ipc - 1) * 100):+.1f}%</em></div>'
        for x in valid
    ) or '<p>No completed IPC result is available yet.</p>'
    rows = "".join("<tr>" + "".join(f"<td>{html.escape(str(x[k]))}</td>" for k in ("policy", "workload", "status", "ipc_text", "instructions", "cycles", "l1d_miss", "llc_miss", "fills", "useless", "time")) + "</tr>" for x in logs)
    latest = logs[-1] if logs else {"status":"—","ipc_text":"—","instructions":"—","cycles":"—","fills":"—","useless":"—","tail":""}
    cards = "".join(f'<div class="card"><small>{a}</small><strong>{html.escape(str(b))}</strong></div>' for a,b in (("Latest status",latest["status"]),("Latest IPC",latest["ipc_text"]),("Instructions",latest["instructions"]),("Cycles",latest["cycles"]),("L1D misses",latest.get("l1d_miss","—")),("LLC misses",latest.get("llc_miss","—"))))
    table = rows or '<tr><td colspan="11">No logs found.</td></tr>'
    same_ipc = len({x["ipc_text"] for x in valid}) == 1 if valid else False
    note = "All completed policies have the same IPC in this workload." if same_ipc else "IPC differs across at least some policies in this workload."
    behavior_values = [x for x in logs if isinstance(x.get("llc_miss"), int)]
    max_llc = max((x["llc_miss"] for x in behavior_values), default=1)
    llc_bars = "".join(f'<div class="barrow"><span>{html.escape(x["policy"])}</span><div class="bar llc" style="width:{max(3, x["llc_miss"] / max_llc * 100):.1f}%"></div><b>{x["llc_miss"]:,}</b></div>' for x in behavior_values)
    eviction_values = [x for x in logs if str(x.get("useless", "")).isdigit()]
    max_evict = max((int(x["useless"]) for x in eviction_values), default=1)
    eviction_bars = "".join(f'<div class="barrow"><span>{html.escape(x["policy"])}</span><div class="bar evict" style="width:{max(3, int(x["useless"]) / max_evict * 100):.1f}%"></div><b>{int(x["useless"]):,}</b></div>' for x in eviction_values)
    return f'''<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>P09 ChampSim Comparison Dashboard</title>
<style>body{{font-family:Segoe UI,Arial,sans-serif;max-width:1400px;margin:0 auto;padding:28px;background:linear-gradient(135deg,#eef5fb,#f8fafc);color:#17202a}}h1{{color:#123b5d;margin-bottom:4px}}h2{{color:#174d72;border-bottom:2px solid #d7e2ea;padding-bottom:8px;margin-top:30px}}.subtitle{{color:#607080;margin-top:0}}.cards{{display:flex;flex-wrap:wrap;gap:14px}}.card{{background:#fff;border-radius:12px;padding:16px 20px;min-width:145px;box-shadow:0 3px 12px #cdd8e2}}small{{display:block;color:#62727d;font-size:12px}}strong{{display:block;font-size:24px;margin-top:6px;color:#123b5d}}.note{{background:#fff8df;border-left:6px solid #e0ad2f;padding:14px 16px;border-radius:6px;line-height:1.5}}.barrow{{display:grid;grid-template-columns:190px minmax(120px,1fr) 60px 60px;align-items:center;gap:12px;margin:10px 0}}.barrow span{{font-weight:600;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}}.barrow em{{font-style:normal;color:#14734b;font-weight:700}}.bar{{height:24px;background:linear-gradient(90deg,#247bb0,#53a9d5);border-radius:5px;min-width:4px}}table{{border-collapse:separate;border-spacing:0;width:100%;background:#fff;font-size:13px;box-shadow:0 2px 10px #d5dee6;overflow:hidden;border-radius:8px}}th,td{{border-bottom:1px solid #e1e8ee;padding:10px;text-align:left;vertical-align:top}}th{{background:#1f5d85;color:#fff;position:sticky;top:0}}tr:nth-child(even){{background:#f7fbfe}}.badge{{font-weight:700;color:#14734b}}pre{{white-space:pre-wrap;background:#17202a;color:#e8f1f5;padding:15px;border-radius:8px;max-height:360px;overflow:auto}}@media(max-width:800px){{.barrow{{grid-template-columns:130px minmax(80px,1fr) 55px 55px}}table{{font-size:11px}}th,td{{padding:6px}}}}</style></head><body>
<h1>P09 ChampSim Comparison Dashboard</h1><p class="subtitle">Automatic summary of the latest ChampSim workload and policy runs.</p><div class="cards">{cards}</div>
<h2>Performance comparison</h2><div class="note">{html.escape(note)} Higher IPC is better. The percentage at right is relative to the Baseline (DRRIP) run. Compare policies only when trace, cache configuration, warm-up, and simulation length are identical.</div>{bars}
<h2>Cache-behavior comparison</h2><h3>LLC misses</h3>{llc_bars or '<p>No LLC statistics available.</p>'}<h3>Useless prefetch evictions</h3>{eviction_bars or '<p>No prefetch statistics available.</p>'}
<h2>Readable results table</h2><table><tr><th>Policy</th><th>Workload</th><th>Status</th><th>IPC</th><th>Instructions</th><th>Cycles</th><th>L1D misses</th><th>LLC misses</th><th>Prefetch fills</th><th>Useless evictions</th><th>Time</th></tr>{table}</table>
<h2>Technical details</h2><details><summary>Show latest raw simulator output</summary><pre>{html.escape(latest["tail"])}</pre></details></body></html>'''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs-dir", required=True)
    ap.add_argument("--output", required=True)
    ap.add_argument("--input")
    ap.add_argument("--labels", help="Comma-separated log stems to include")
    args = ap.parse_args()
    run_dir = pathlib.Path(args.runs_dir)
    paths = sorted(run_dir.glob("*.log"))
    if args.labels:
        wanted = {x.strip() for x in args.labels.split(",") if x.strip()}
        paths = [p for p in paths if p.stem in wanted]
    if args.input and pathlib.Path(args.input).exists() and pathlib.Path(args.input) not in paths:
        paths.append(pathlib.Path(args.input))
    out = pathlib.Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(report([parse_log(p) for p in paths]), encoding="utf-8")
    print(out)


if __name__ == "__main__":
    main()
