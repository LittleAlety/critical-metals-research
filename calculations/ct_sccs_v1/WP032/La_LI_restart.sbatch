#!/bin/bash
#SBATCH --partition=hpxg
#SBATCH --job-name=opt_La_LI_r2
#SBATCH --nodes=1
#SBATCH --ntasks-per-node=8
#SBATCH --time=20:00:00
#SBATCH --output=%x-%j.out
module load openmpi/5.0
source $HOME/project/soft/orca/env.sh
cd "$HOME/project/u405_v9" || exit 1
"$ORCA_DIR/orca" La_LI_restart.inp > La_LI_restart.out 2>&1
echo "La_LI_restart exit: $?"
grep -E "FINAL SINGLE POINT ENERGY|TERMINATED NORMALLY|HURRAY" La_LI_restart.out | tail -3
