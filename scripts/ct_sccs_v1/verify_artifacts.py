#!/usr/bin/env python
"""Archive standard outputs for a CT-SCCS v1 work package."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
PROG = os.path.join(REPO, "research_program", "ct_sccs_v1")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(65536), b""):
            h.update(b)
    return h.hexdigest()


def write_sha256sums(outdir):
    lines = []
    for root, _, files in os.walk(outdir):
        for name in sorted(files):
            if name == "SHA256SUMS.txt":
                continue
            p = os.path.join(root, name)
            rel = os.path.relpath(p, outdir).replace("\\", "/")
            lines.append(f"{sha256(p)}  {rel}")
    lines.sort()
    with open(os.path.join(outdir, "SHA256SUMS.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("wp")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    outdir = args.out or os.path.join(REPO, "outputs", "ct_sccs_v1", args.wp)
    os.makedirs(outdir, exist_ok=True)
    write_sha256sums(outdir)
    print("wrote SHA256SUMS.txt in", outdir)


if __name__ == "__main__":
    main()
