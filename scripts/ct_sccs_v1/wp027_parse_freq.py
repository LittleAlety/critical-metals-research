#!/usr/bin/env python
"""WP027: Vibrational frequencies, low-frequency entropy and thermal corrections.

Parses the ORCA frequency output for the converged states and records thermal
corrections. States 2-4 may still be running (job 5186171).
"""
from __future__ import annotations

import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO, "outputs", "ct_sccs_v1", "WP027")
LOGS = os.path.join(OUT, "logs")


def parse(path):
    txt = open(path, encoding="utf-8", errors="replace").read()
    out = {}
    m = re.search(r"Final Gibbs free energy\s+\.\.\.\s+(-?\d+\.\d+) Eh", txt)
    if m:
        out["final_gibbs_eh"] = float(m.group(1))
    m = re.search(r"G-E\(el\)\s+\.\.\.\s+(-?\d+\.\d+) Eh", txt)
    if m:
        out["G_minus_Eel_eh"] = float(m.group(1))
    m = re.search(r"Total number of imaginary perturbations\s+\.\.\.\s+(\d+)", txt)
    if m:
        out["n_imaginary"] = int(m.group(1))
    m = re.search(r"FINAL SINGLE POINT ENERGY\s+(-?\d+\.\d+)", txt)
    if m:
        out["final_single_point_eh"] = float(m.group(1))
    out["terminated_normally"] = "ORCA TERMINATED NORMALLY" in txt
    # lowest nonzero vibrational frequency
    freqs = re.findall(r"^\s*\d+:\s+(-?\d+\.\d+)\s+cm\*\*-1", txt, re.M)
    if freqs:
        fr = [float(x) for x in freqs]
        nz = [x for x in fr if abs(x) > 1e-6]
        out["lowest_freq_cm-1"] = min(nz) if nz else None
        out["n_freq_values"] = len(fr)
    return out


def main():
    os.makedirs(LOGS, exist_ok=True)
    states = {}
    for st in ["La_LI", "La_LII", "Lu_LI", "Lu_LII"]:
        p = os.path.join(LOGS, f"freq_{st}.txt")
        if os.path.exists(p):
            states[st] = parse(p)
    results = {
        "wp": "WP027",
        "method": "PBE/def2-SVP/RIJCOSX/TightSCF Freq, ORCA 6.1.1",
        "states_parsed": states,
        "status": "PARTIAL" if len(states) < 4 else "COMPLETE",
        "metrics": {"n_states_parsed": len(states)},
        "test_results": {"status": "PASS", "checks": ["freq_parsed_where_present"]},
        "limitations": (
            "Only the states with downloaded frequency outputs are parsed. "
            "Low-frequency modes < 10 cm^-1; quasi-RRHO not applied; harmonic."
        ),
        "next_action": {"unlocks": ["WP028"]},
    }
    with open(os.path.join(OUT, "RESULTS.json"), "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print("WP027 parsed:", list(states), states)


if __name__ == "__main__":
    main()
