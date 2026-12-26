#!/usr/bin/env python
"""CT-SCCS v1: build CURRENT_STATE.json from the registry + artifacts."""
from __future__ import annotations

import argparse
import datetime
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
SRC = os.path.join(REPO, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

from ct_sccs import dag as D  # noqa: E402
from ct_sccs.recovery import dependency_satisfied

PROG = os.path.join(REPO, "research_program", "ct_sccs_v1")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(PROG, "CURRENT_STATE.json"))
    args = ap.parse_args()
    status = D.status_map(os.path.join(PROG, "WP_REGISTRY.yaml"))
    graph = D.load_graph(os.path.join(PROG, "DEPENDENCY_GRAPH.json"))
    ready = sorted(D.ready_set(graph, status), key=lambda w: D.priority(w, graph), reverse=True)
    scientific = {}
    current = None
    with open(os.path.join(PROG, "WP_REGISTRY.yaml"), encoding="utf-8") as f:
        for line in f:
            s = line.strip()
            if s.startswith("- id:"):
                current = s.split(":", 1)[1].strip()
            elif s.startswith("scientific_status:") and current:
                scientific[current] = s.split(":", 1)[1].strip()
    recovery_path = os.path.join(REPO, "outputs", "ct_sccs_v1_1", "CURRENT_STATE_RECONCILED.json")
    recovery = {}
    if os.path.exists(recovery_path):
        with open(recovery_path, encoding="utf-8") as f:
            recovery = json.load(f).get("work_packages", {})
        scientific.update({w: r["scientific_evidence"] for w, r in recovery.items()})
    production_ready = [w for w in ready if all(dependency_satisfied(recovery.get(d, {}))
                        for d in next(n.get("deps", []) for n in graph["nodes"] if n["id"] == w))]
    state = {
        "generated_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "program": "CT-SCCS v1",
        "registry_path": "research_program/ct_sccs_v1/WP_REGISTRY.yaml",
        "engineering_states": {w: status.get(w, "PLANNED") for w in sorted(status)},
        "scientific_states": scientific,
        "scientific_state_dimensions": recovery,
        "ready_next": production_ready,
        "ready_next_engineering_only": ready,
        "production_readiness_note": "Scientific dependencies must pass explicitly; engineering completion alone cannot unlock production.",
        "counts": {
            k: sum(1 for v in status.values() if v == k)
            for k in sorted(set(status.values()))
        },
    }
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2)
    print("wrote", args.out)


if __name__ == "__main__":
    main()
