#!/usr/bin/env python3
"""Reproducibility guard for the U37 common-ligand-pair cross-source result.

Reads outputs/u37/U37_CROSS_LIGANDPAIR_CHECK.csv and checks the predeclared
five metal pairs, numeric values, and 4/5 sign flips. It does not recompute
from raw matrices; it guards the published derived table against accidental
mix-up with U37_CROSS_SOURCE_CHECK.csv.
"""
from __future__ import annotations
import csv
from pathlib import Path

EXPECTED = {
    "Nd-Gd": (3.853, -2.535, False),
    "Sm-Gd": (3.231, -1.850, False),
    "Eu-Gd": (-3.042, -0.707, True),
    "La-Lu": (4.686, -0.035, False),
    "Nd-Dy": (5.480, -1.185, False),
}

def main() -> int:
    path = Path("outputs/u37/U37_CROSS_LIGANDPAIR_CHECK.csv")
    with path.open(encoding="utf-8-sig", newline="") as f:
        rows = {r["metal_pair"]: r for r in csv.DictReader(f)}
    assert set(rows) == set(EXPECTED), f"unexpected pair set: {sorted(rows)}"
    flips = 0
    for pair, (s_exp, m_exp, agree_exp) in EXPECTED.items():
        row = rows[pair]
        s, m = float(row["stamberga_ddG"]), float(row["mowafy_ddG"])
        agree = row["sign_agree"].strip().lower() == "true"
        assert abs(s - s_exp) < 0.00051, (pair, "Stamberga", s)
        assert abs(m - m_exp) < 0.00051, (pair, "Mowafy", m)
        assert agree == agree_exp, (pair, "sign_agree", agree)
        flips += not agree
    assert flips == 4, f"expected 4/5 flips, observed {flips}/5"
    print("PASS: common TODGA→DMDODGA pair; 4/5 sign flips.")
    print("NOTE: this validates the derived CSV only, not raw extraction or causal attribution.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
