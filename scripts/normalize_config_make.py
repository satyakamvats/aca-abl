#!/usr/bin/env python3
"""Normalize generated ChampSim Make paths for MSYS2 while preserving continuations."""
import pathlib
import sys

path = pathlib.Path(sys.argv[1])
out = []
for line in path.read_text(encoding="utf-8").splitlines(keepends=True):
    newline = "\n" if line.endswith("\n") else ""
    body = line[:-1] if newline else line
    continuation = body.endswith("\\")
    if continuation:
        body = body[:-1]
    body = body.replace("\\", "/")
    if continuation:
        body += "\\"
    out.append(body + newline)
path.write_text("".join(out), encoding="utf-8")
