#!/usr/bin/env python3
"""Create a compact, presentation-friendly summary from a ChampSim text log."""
import argparse
import pathlib
import re


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("log")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    text = pathlib.Path(args.log).read_text(encoding="utf-8", errors="replace")

    sim = re.findall(
        r"CPU 0 cumulative IPC:\s*([0-9.]+) instructions:\s*(\d+) cycles:\s*(\d+)", text
    )
    traces = re.findall(r'CPU 0 runs (.+)', text)
    fills = re.findall(r"P09_PREFETCH_FILL_COUNT\s+(\d+)", text)
    useless = re.findall(r"P09_USELESS_PREFETCH_EVICTIONS\s+(\d+)", text)
    duration = re.findall(r"Simulation time:\s*([^\)]+)", text)

    lines = [
        "P09 ChampSim Run Summary",
        "========================",
        f"Status: {'COMPLETED' if 'ChampSim completed all CPUs' in text else 'CHECK LOG'}",
        f"Trace: {traces[-1] if traces else 'not found'}",
    ]
    if sim:
        ipc, instructions, cycles = sim[-1]
        lines += [
            f"Instructions: {instructions}",
            f"Cycles: {cycles}",
            f"IPC: {ipc}",
        ]
    if duration:
        lines.append(f"Simulation time: {duration[-1].strip()}")
    if fills:
        lines.append(f"P09 prefetch fills: {fills[-1]}")
    if useless:
        lines.append(f"P09 useless prefetch evictions: {useless[-1]}")
    lines += [
        "",
        "Interpretation:",
        "IPC is instructions completed per cycle; higher IPC is better when comparing identical traces and windows.",
        "This is one policy/trace run. A performance claim requires the matching baseline and additional traces.",
    ]
    pathlib.Path(args.out).write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
