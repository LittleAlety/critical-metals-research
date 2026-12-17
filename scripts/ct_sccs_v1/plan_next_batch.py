#!/usr/bin/env python
"""CT-SCCS v1 scheduler: plan the next batch of executable work packages."""
from __future__ import annotations

import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
SRC = os.path.join(REPO, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

from ct_sccs import dag as D  # noqa: E402

PROG = os.path.join(REPO, "research_program", "ct_sccs_v1")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=10)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    graph = D.load_graph(os.path.join(PROG, "DEPENDENCY_GRAPH.json"))
    cycles = D.detect_cycles(graph)
    if cycles:
        print("ERROR: cycle detected:", cycles, file=sys.stderr)
        sys.exit(1)
    bad = D.missing_deps(graph)
    if bad:
        print("ERROR: unknown deps:", bad, file=sys.stderr)
        sys.exit(1)

    status = D.status_map(os.path.join(PROG, "WP_REGISTRY.yaml"))
    ready = D.ready_set(graph, status)
    ready = sorted(ready, key=lambda w: D.priority(w, graph), reverse=True)

    if args.json:
        print(json.dumps({"ready": ready[: args.limit]}, indent=2))
    else:
        print(f"READY ({len(ready)}):")
        for w in ready[: args.limit]:
            print(f"  {w}")


if __name__ == "__main__":
    main()
