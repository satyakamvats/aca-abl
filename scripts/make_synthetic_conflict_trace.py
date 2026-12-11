#!/usr/bin/env python3
"""Create a labeled ChampSim trace that repeatedly conflicts in one LLC set.

The trace uses five cache lines with the same LLC set index. The stress mode
uses a four-way LLC, so every policy must make replacement decisions.
"""
import argparse
import struct
from pathlib import Path

RECORD = struct.Struct("<Q8B6Q")  # ChampSim input_instr: 64 bytes


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("output")
    parser.add_argument("--instructions", type=int, default=1_200_000)
    args = parser.parse_args()
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    conflict_lines = [0x1000 + (i * 4096) for i in range(5)]
    with out.open("wb") as stream:
        for i in range(args.instructions):
            address = conflict_lines[i % len(conflict_lines)]
            stream.write(RECORD.pack(
                0x400000 + (i % 256) * 4,
                0, 0, 0, 0, 0, 0, 0, 0,
                0, 0, address, 0, 0, 0,
            ))
    print(f"Created {args.instructions} instructions: {out}")


if __name__ == "__main__":
    main()
