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
    return {"label": path.stem, "status": "COMPLETED" if "ChampSim completed all CPUs" in text else "CHECK LOG",
            "trace": trace[-1] if trace else "not found", "ipc": float(ipc) if ipc != "—" else None,
            "ipc_text": ipc, "instructions": instructions, "cycles": cycles,
            "fills": fills[-1] if fills else "—", "useless": useless[-1] if useless else "—",
            "time": duration[-1].strip() if duration else "—", "tail": text[-5000:]}


def report(logs):
    valid = [x for x in logs if x["ipc"] is not None]
    maximum = max((x["ipc"] for x in valid), default=1.0)
    bars = "".join(
        f'<div class="barrow"><span>{html.escape(x["label"])}</span><div class="bar" style="width:{max(3, x["ipc"] / maximum * 100):.1f}%"></div><b>{x["ipc_text"]}</b></div>'
        for x in valid
    ) or '<p>No completed IPC result is available yet.</p>'
    rows = "".join("<tr>" + "".join(f"<td>{html.escape(str(x[k]))}</td>" for k in ("label", "status", "trace", "ipc_text", "instructions", "cycles", "fills", "useless", "time")) + "</tr>" for x in logs)
    latest = logs[-1] if logs else {"status":"—","ipc_text":"—","instructions":"—","cycles":"—","fills":"—","useless":"—","tail":""}
    cards = "".join(f'<div class="card"><small>{a}</small><strong>{html.escape(str(b))}</strong></div>' for a,b in (("Status",latest["status"]),("IPC",latest["ipc_text"]),("Instructions",latest["instructions"]),("Cycles",latest["cycles"]),("Prefetch fills",latest["fills"]),("Useless evictions",latest["useless"])))
    table = rows or '<tr><td colspan="9">No logs found.</td></tr>'
    return f'''<!doctype html><html><head><meta charset="utf-8"><title>P09 ChampSim Run Report</title>
<style>body{{font-family:Segoe UI,Arial;max-width:1200px;margin:30px auto;padding:0 20px;background:#f4f6f8;color:#17202a}}h1{{color:#123b5d}}h2{{border-bottom:2px solid #d7e2ea;padding-bottom:6px;margin-top:28px}}.cards{{display:flex;flex-wrap:wrap;gap:12px}}.card{{background:white;border-radius:8px;padding:14px 18px;min-width:145px;box-shadow:0 1px 4px #ccd3d8}}small{{display:block;color:#62727d}}strong{{display:block;font-size:23px;margin-top:5px}}table{{border-collapse:collapse;width:100%;background:white;font-size:13px}}th,td{{border:1px solid #d8e0e6;padding:8px;text-align:left;vertical-align:top}}th{{background:#1f5d85;color:white}}tr:nth-child(even){{background:#f8fbfd}}.barrow{{display:flex;align-items:center;gap:10px;margin:9px 0}}.barrow span{{width:220px;font-family:Consolas,monospace}}.bar{{height:20px;background:#2f80b7;border-radius:3px;min-width:3px}}pre{{white-space:pre-wrap;background:#17202a;color:#e8f1f5;padding:15px;border-radius:6px;max-height:420px;overflow:auto}}.note{{background:#fff8df;border-left:5px solid #e0ad2f;padding:12px 15px}}</style></head><body>
<h1>P09 ChampSim Run Report</h1><p>Generated automatically after the latest run.</p><div class="cards">{cards}</div>
<h2>IPC comparison</h2>{bars}<h2>All recorded runs</h2><table><tr><th>Run</th><th>Status</th><th>Trace</th><th>IPC</th><th>Instructions</th><th>Cycles</th><th>Prefetch fills</th><th>Useless evictions</th><th>Time</th></tr>{table}</table>
<h2>How to interpret this</h2><div class="note">Higher IPC means more instructions completed per cycle. Fair comparisons use the same trace, warm-up, simulation length and configuration. A performance claim requires the DRRIP baseline and matching policy runs.</div>
<h2>Latest raw output tail</h2><pre>{html.escape(latest["tail"])}</pre></body></html>'''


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
