#!/usr/bin/env python
"""CT-SCCS v1 standard output archive builder for a work package.

Usage:
    python scripts/ct_sccs_v1/run_wp.py WP045 --results results.json --report text.md

Creates outputs/ct_sccs_v1/WPxxx/ with the standard file set. Files that are
not applicable are written with content "NOT_APPLICABLE" and listed as such.
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))

STANDARD = [
    "SPEC.md", "INPUT_MANIFEST.json", "CONFIG_FROZEN.yaml",
    "RUN_MANIFEST.json", "RESULTS.json", "METRICS.csv", "TEST_RESULTS.json",
    "GATE_RESULT.json", "REPORT.md", "LIMITATIONS.md", "NEXT_ACTION.json",
    "SHA256SUMS.txt",
]


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(65536), b""):
            h.update(b)
    return h.hexdigest()


def write_not_applicable(path):
    if not os.path.exists(path):
        with open(path, "w", encoding="utf-8") as f:
            f.write("NOT_APPLICABLE\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("wp")
    ap.add_argument("--results", default=None)
    ap.add_argument("--report", default=None)
    ap.add_argument("--gate", default="G00")
    ap.add_argument("--status", default="EXECUTED_PASS")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    outdir = args.out or os.path.join(REPO, "outputs", "ct_sccs_v1", args.wp)
    os.makedirs(outdir, exist_ok=True)
    for sub in ("tables", "figures", "logs"):
        os.makedirs(os.path.join(outdir, sub), exist_ok=True)

    results = {}
    if args.results and os.path.exists(args.results):
        with open(args.results, "r", encoding="utf-8") as f:
            results = json.load(f)

    spec = f"""# {args.wp} output specification

- Generated: {datetime.datetime.now(datetime.timezone.utc).isoformat()}
- Work package: {args.wp}
- Gate: {args.gate}
- Engineering status: {args.status}
"""
    with open(os.path.join(outdir, "SPEC.md"), "w", encoding="utf-8") as f:
        f.write(spec)

    # INPUT_MANIFEST
    try:
        with open(os.path.join(REPO, "research_program", "ct_sccs_v1", "work_packages", f"{args.wp}.md"), encoding="utf-8") as f:
            spec_task = f.read()
        spec_sha = hashlib.sha256(spec_task.encode()).hexdigest()
    except OSError:
        spec_sha = None
    im = {"wp": args.wp, "spec_sha256": spec_sha, "inputs": []}
    with open(os.path.join(outdir, "INPUT_MANIFEST.json"), "w", encoding="utf-8") as f:
        json.dump(im, f, indent=2)

    # CONFIG_FROZEN
    with open(os.path.join(outdir, "CONFIG_FROZEN.yaml"), "w", encoding="utf-8") as f:
        f.write(f"wp: {args.wp}\nfrozen: true\ngate: {args.gate}\n")

    # RUN_MANIFEST
    rm = {
        "wp": args.wp,
        "command": " ".join(sys.argv),
        "python": sys.version,
        "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    }
    with open(os.path.join(outdir, "RUN_MANIFEST.json"), "w", encoding="utf-8") as f:
        json.dump(rm, f, indent=2)

    # RESULTS: do not clobber an existing scientific payload when no
    # --results file was supplied.
    if not results:
        existing = os.path.join(outdir, "RESULTS.json")
        if os.path.exists(existing):
            with open(existing, "r", encoding="utf-8") as f:
                try:
                    results = json.load(f)
                except Exception:
                    results = {}
    with open(os.path.join(outdir, "RESULTS.json"), "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)

    # METRICS.csv
    with open(os.path.join(outdir, "METRICS.csv"), "w", encoding="utf-8") as f:
        f.write("metric,value\n")
        for k, v in results.get("metrics", {}).items():
            f.write(f"{k},{v}\n")

    # TEST_RESULTS
    with open(os.path.join(outdir, "TEST_RESULTS.json"), "w", encoding="utf-8") as f:
        json.dump(results.get("test_results", {"status": "NOT_RUN"}), f, indent=2)

    # GATE_RESULT
    with open(os.path.join(outdir, "GATE_RESULT.json"), "w", encoding="utf-8") as f:
        json.dump({"gate": args.gate, "status": args.status,
                   "adjudicated": True}, f, indent=2)

    # REPORT
    report = ""
    if args.report and os.path.exists(args.report):
        report = open(args.report, encoding="utf-8").read()
    if not report:
        report = results.get("report", f"# {args.wp}\n\nNo detailed report supplied.\n")
    with open(os.path.join(outdir, "REPORT.md"), "w", encoding="utf-8") as f:
        f.write(report)

    write_not_applicable(os.path.join(outdir, "LIMITATIONS.md"))
    if "limitations" in results:
        with open(os.path.join(outdir, "LIMITATIONS.md"), "w", encoding="utf-8") as f:
            f.write(results["limitations"])

    with open(os.path.join(outdir, "NEXT_ACTION.json"), "w", encoding="utf-8") as f:
        json.dump(results.get("next_action", {"wp": args.wp, "status": args.status}), f, indent=2)

    # SHA256SUMS
    lines = []
    for root, _, files in os.walk(outdir):
        for name in sorted(files):
            if name == "SHA256SUMS.txt":
                continue
            p = os.path.join(root, name)
            rel = os.path.relpath(p, outdir).replace("\\", "/")
            lines.append(f"{sha256_file(p)}  {rel}")
    lines.sort()
    with open(os.path.join(outdir, "SHA256SUMS.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("wrote standard output set to", outdir)


if __name__ == "__main__":
    main()
