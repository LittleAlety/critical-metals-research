"""CT-SCCS v1 DAG: dependency checks, cycle detection, status computation."""
from __future__ import annotations

import csv
import json
import os

ENGINEERING_STATES = [
    "PLANNED", "READY", "RUNNING", "WAITING_HPC", "NEEDS_REVIEW",
    "RETRYABLE", "BLOCKED", "EXECUTED_PASS", "EXECUTED_FAIL", "CLOSED",
    "SUPERSEDED",
]

SCIENTIFIC_STATES = [
    "NOT_TESTED", "SUPPORTED", "SUPPORTED_CONDITIONALLY", "NOT_SUPPORTED",
    "FALSIFIED_WITHIN_DOMAIN", "INCONCLUSIVE", "NOT_IDENTIFIABLE",
    "NOT_COMPUTABLE", "PROSPECTIVE_BLOCKED",
]

# Executed states that satisfy a dependency for readiness.
DONE_STATES = {"EXECUTED_PASS", "CLOSED"}


def load_graph(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def detect_cycles(graph: dict) -> list[list[str]]:
    """Return any cycles in the dependency graph (empty if acyclic)."""
    nodes = {n["id"]: set(n.get("deps", [])) for n in graph["nodes"]}
    visiting, visited, stack, cycles = set(), set(), [], []

    def dfs(node):
        visiting.add(node)
        stack.append(node)
        for d in nodes.get(node, ()):
            if d not in nodes:
                continue
            if d in visiting:
                i = stack.index(d)
                cycles.append(stack[i:] + [d])
            elif d not in visited:
                dfs(d)
        stack.pop()
        visiting.discard(node)
        visited.add(node)

    for n in nodes:
        if n not in visited:
            dfs(n)
    return cycles


def missing_deps(graph: dict) -> list[str]:
    ids = {n["id"] for n in graph["nodes"]}
    bad = []
    for n in graph["nodes"]:
        for d in n.get("deps", []):
            if d not in ids:
                bad.append(f"{n['id']} -> {d}")
    return bad


def status_map(registry_path: str) -> dict[str, str]:
    """Parse simple YAML registry without PyYAML dependence.

    Returns {wp_id: engineering_status}.
    """
    out = {}
    cur = None
    with open(registry_path, "r", encoding="utf-8") as f:
        for line in f:
            s = line.strip()
            if s.startswith("- id:"):
                cur = s.split(":", 1)[1].strip()
            elif s.startswith("engineering_status:") and cur:
                out[cur] = s.split(":", 1)[1].strip()
    return out


def ready_set(graph: dict, status: dict[str, str]) -> list[str]:
    """Nodes whose every dependency is DONE and own state is PLANNED/READY."""
    done = {w for w, s in status.items() if s in DONE_STATES}
    ready = []
    for n in graph["nodes"]:
        wp = n["id"]
        if status.get(wp) not in ("PLANNED", "READY", "RETRYABLE"):
            continue
        if all(d in done for d in n.get("deps", [])):
            ready.append(wp)
    return ready


def priority(wp: str, graph: dict) -> tuple:
    """Higher priority first.

    Value = (number of downstream dependents unlocked, -stage order, wp id).
    Deterministic tie-break.
    """
    reverse: dict[str, list[str]] = {}
    for n in graph["nodes"]:
        for d in n.get("deps", []):
            reverse.setdefault(d, []).append(n["id"])
    # how many nodes transitively depend on wp
    seen: set[str] = set()

    def count(w):
        for c in reverse.get(w, ()):
            if c not in seen:
                seen.add(c)
                count(c)

    count(wp)
    stage = next((n.get("stage", "") for n in graph["nodes"] if n["id"] == wp), "")
    return (len(seen), stage, wp)
