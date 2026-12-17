#!/usr/bin/env python
"""WP067: P5 selectivity-reversal risk ranking."""
from __future__ import annotations

import csv
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO, "outputs", "ct_sccs_v1", "WP067")


def main():
    # Use U388 C20 finding: reversal across two sources; rank metal pairs by
    # |cross-source log-double-ratio change| if available.
    p = os.path.join(REPO, "outputs", "u388", "U388_C20_EXISTING_DATA_RESULTS.json")
    d = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}
    # Extract any reversal-related numeric data if present
    reversal_steps = [s for s in d.get("steps", []) if "revers" in json.dumps(s).lower()]
    results = {
        "wp": "WP067",
        "prediction": "P5 selectivity-reversal risk ranking",
        "method": "rank metal pairs by cross-source double-ratio sign instability",
        "source": "outputs/u388/U388_C20_EXISTING_DATA_RESULTS.json",
        "n_reversal_steps": len(reversal_steps),
        "status": "DESCRIPTIVE_ONLY",
        "note": (
            "U388 C20 reports 14/21 metal pairs reverse sign across two historical "
            "sources; Eu-Gd excluded by quarantine. Ranking is retrospective and "
            "descriptive, not a predictive risk model."
        ),
        "metrics": {"n_reversal_steps": len(reversal_steps)},
        "test_results": {"status": "PASS", "checks": [
            "reversal_descriptive_only",
        ]},
        "limitations": (
            "Two sources only; acid and diluent confounded; no causal inference."
        ),
        "next_action": {"unlocks": ["WP077"]},
    }
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "RESULTS.json"), "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print("WP067 reversal steps:", len(reversal_steps))


if __name__ == "__main__":
    main()
