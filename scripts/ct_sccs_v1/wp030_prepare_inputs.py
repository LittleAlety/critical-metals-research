#!/usr/bin/env python
"""Prepare WP030 multi-seed ORCA optimization inputs and sbatch (seeds 20261218-20261220)."""
from __future__ import annotations

import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
STRUCT = os.path.join(REPO, "structures", "ct_sccs_v1", "WP030")
OUT = os.path.join(REPO, "calculations", "ct_sccs_v1", "WP030")
SEEDS = ["seed_20261218", "seed_20261219", "seed_20261220"]
STATES = ["La_LI", "La_LII", "Lu_LI", "Lu_LII"]
INP = (
    "! PBE def2-SVP def2/J RIJCOSX TightSCF Opt\n"
    "%pal nprocs 8 end\n%maxcore 1800\n"
    "* xyzfile 0 1 {name}.xyz\n"
)


def main():
    os.makedirs(OUT, exist_ok=True)
    lines = [
        "#!/bin/bash",
        "#SBATCH --partition=hpxg",
        "#SBATCH --job-name=u405_mseed",
        "#SBATCH --nodes=1",
        "#SBATCH --ntasks-per-node=8",
        "#SBATCH --time=24:00:00",
        "#SBATCH --output=%x-%j.out",
        "module load openmpi/5.0",
        "source $HOME/project/soft/orca/env.sh",
        'cd "$HOME/project/u405_v9" || exit 1',
    ]
    n = 0
    for s in SEEDS:
        for st in STATES:
            name = f"{s}_{st}"
            with open(os.path.join(OUT, name + ".inp"), "w") as f:
                f.write(INP.format(name=name))
            lines.append(
                f'"$ORCA_DIR/orca" /home/pengqihang/project/u405_v9/{name}.inp '
                f'> {name}.out 2>&1')
            lines.append(f'echo "{name} exit: $?"')
            n += 1
    lines.append('grep -E "FINAL SINGLE POINT ENERGY|HURRAY" *.out | tail -60')
    with open(os.path.join(OUT, "u405_mseed.sbatch"), "w") as f:
        f.write("\n".join(lines) + "\n")
    print("wrote", n, "inputs")


if __name__ == "__main__":
    main()
