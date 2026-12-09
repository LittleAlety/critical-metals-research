#!/usr/bin/env python3
import argparse

def derive_D(fraction: float, a_over_o: float) -> float:
    if not (0.0 < fraction < 1.0):
        raise ValueError("fraction must be strictly between 0 and 1")
    if a_over_o <= 0:
        raise ValueError("A/O must be positive")
    return (fraction / (1.0 - fraction)) * a_over_o

if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Derive D from extraction fraction and A/O.")
    p.add_argument("--fraction", type=float, required=True)
    p.add_argument("--A-over-O", dest="a_over_o", type=float, required=True)
    a = p.parse_args()
    print(f"D_derived={derive_D(a.fraction, a.a_over_o):.12g}")
    print("WARNING: valid only for a two-phase equilibrium balance without precipitation, third phase, entrainment, sampling loss or volume change.")
