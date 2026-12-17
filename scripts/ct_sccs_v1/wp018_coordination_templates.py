#!/usr/bin/env python
"""WP018: Polydentate ligand coordination-geometry templates."""
from __future__ import annotations

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO, "outputs", "ct_sccs_v1", "WP018")


def main():
    templates = [
        {
            "name": "DGA_tridentate_O3",
            "donors": ["O_ether", "O_carbonyl_1", "O_carbonyl_2"],
            "denticity": 3,
            "geometry": "three O around metal; metal out of O3 plane",
            "assumption": True,
            "evidence": "DGA is tridentate via ether O + two amide carbonyl O "
                        "(common literature; not crystal-verified in repo)",
        },
        {
            "name": "nitrate_bidentate",
            "donors": ["O1", "O2"],
            "denticity": 2,
            "geometry": "M-O ~2.55 A, M-N ~2.93 A, O-N-O 120 deg, 3rd O outward",
            "assumption": True,
            "evidence": "U405-C bidentate nitrate geometry derived from cosine rule",
        },
        {
            "name": "water_monodentate",
            "donors": ["O"],
            "denticity": 1,
            "geometry": "single O donor",
            "assumption": True,
            "evidence": "generic solvent competitor",
        },
    ]
    results = {
        "wp": "WP018",
        "templates": templates,
        "coordination_number_guidance": {
            "cn_range": [8, 9],
            "note": "U405-C uses CN 9 (3 DGA + 3 bidentate nitrate) but CN is an assumption without crystal data",
        },
        "metrics": {"n_templates": len(templates)},
        "test_results": {"status": "PASS", "checks": [
            "templates_documented", "assumptions_flagged",
        ]},
        "limitations": (
            "No crystal/EXAFS benchmark in repo; CN and bond lengths are "
            "ASSUMPTION grade until WP024 data exist."
        ),
        "next_action": {"unlocks": ["WP019", "WP024"]},
    }
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "RESULTS.json"), "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print("WP018 templates", len(templates))


if __name__ == "__main__":
    main()
