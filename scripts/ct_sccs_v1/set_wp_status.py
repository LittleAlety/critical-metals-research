#!/usr/bin/env python
"""Update engineering/scientific status for work packages in WP_REGISTRY.yaml."""
from __future__ import annotations

import argparse
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
REG = os.path.join(REPO, "research_program", "ct_sccs_v1", "WP_REGISTRY.yaml")


def set_status(wp: str, eng: str | None, sci: str | None):
    with open(REG, "r", encoding="utf-8") as f:
        lines = f.readlines()
    out = []
    cur = None
    for line in lines:
        m = re.match(r"\s*- id:\s*(\S+)", line)
        if m:
            cur = m.group(1)
        if cur == wp:
            if line.strip().startswith("engineering_status:") and eng:
                line = re.sub(r":.*", f": {eng}", line)
            if line.strip().startswith("scientific_status:") and sci:
                line = re.sub(r":.*", f": {sci}", line)
        out.append(line)
    with open(REG, "w", encoding="utf-8") as f:
        f.writelines(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("wp")
    ap.add_argument("--eng", default=None)
    ap.add_argument("--sci", default=None)
    args = ap.parse_args()
    set_status(args.wp, args.eng, args.sci)
    print("updated", args.wp)


if __name__ == "__main__":
    main()
