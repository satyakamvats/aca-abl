#!/usr/bin/env python3
"""Download and verify only the fixed traces listed in configs/trace_plan.csv."""
import argparse
import csv
import pathlib
import subprocess
from concurrent.futures import ThreadPoolExecutor, as_completed


def manifest_sizes(path):
    rows = {}
    for line in pathlib.Path(path).read_text(encoding="utf-8", errors="replace").splitlines():
        if not line or line.startswith("#"):
            continue
        fields = line.split("\t")
        if fields[0].lower() == "path":
            continue
        if len(fields) >= 2:
            rows[fields[0]] = int(fields[1])
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--plan", required=True)
    ap.add_argument("--root", required=True, help="ChampSim traces directory")
    ap.add_argument("--base", default="https://traces.rbera.com/dpc4")
    ap.add_argument("--workers", type=int, default=4)
    args = ap.parse_args()

    sizes = manifest_sizes(args.manifest)
    rows = list(csv.DictReader(open(args.plan, encoding="utf-8", newline="")))
    if len(rows) != 32:
        raise SystemExit(f"Expected exactly 32 selected traces, found {len(rows)}")
    root = pathlib.Path(args.root)
    jobs = []
    total = sum(sizes[row["path"]] for row in rows)
    for row in rows:
        rel = pathlib.PurePosixPath(row["path"])
        expected = sizes.get(row["path"])
        if expected is None:
            raise SystemExit(f"Selected path is absent from manifest: {row['path']}")
        target = root.joinpath(*rel.parts)
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.exists() and target.stat().st_size == expected:
            print(f"OK {row['path']} ({expected} bytes)", flush=True)
            continue
        if target.exists() and target.stat().st_size > expected:
            print(f"RESET corrupt oversized partial {row['path']}", flush=True)
            target.unlink()
        jobs.append((row["path"], target, expected))

    def download(job):
        rel_path, target, expected = job
        print(f"DOWNLOAD {rel_path} ({expected} bytes)", flush=True)
        last_error = ""
        for attempt in range(1, 9):
            actual = target.stat().st_size if target.exists() else 0
            if actual > expected:
                target.unlink()
                actual = 0
            cmd = [
                "curl.exe", "-L", "--fail", "--retry", "5", "--retry-all-errors",
                "--retry-delay", "2", "--connect-timeout", "30", "--speed-time", "30",
                "--speed-limit", "1024", "--continue-at", "-", "-o", str(target),
                f"{args.base}/{rel_path}",
            ]
            result = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
            actual = target.stat().st_size if target.exists() else -1
            if result.returncode == 0 and actual == expected:
                return rel_path
            last_error = result.stderr[-500:]
            if actual > expected:
                target.unlink()
            print(f"RETRY {attempt}/8 {rel_path}: got {actual}/{expected}", flush=True)
        raise RuntimeError(f"Download failed after retries: {rel_path}\n{last_error}")

    with ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
        futures = [pool.submit(download, job) for job in jobs]
        for future in as_completed(futures):
            print(f"VERIFIED {future.result()}", flush=True)
    print(f"Verified {len(rows)} selected traces; {total} bytes ({total / (1024**3):.2f} GiB)")


if __name__ == "__main__":
    main()
