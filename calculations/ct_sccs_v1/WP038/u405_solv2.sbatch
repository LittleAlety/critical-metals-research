#!/bin/bash
#SBATCH --partition=hpxg
#SBATCH --job-name=u405_solv2
#SBATCH --nodes=1
#SBATCH --ntasks-per-node=8
#SBATCH --time=24:00:00
#SBATCH --output=%x-%j.out
module load openmpi/5.0
source $HOME/project/soft/orca/env.sh
cd "$HOME/project/u405_v9" || exit 1
for x in octanol_La_LI octanol_La_LII octanol_Lu_LI octanol_Lu_LII water_La_LII; do
  "$ORCA_DIR/orca" /home/pengqihang/project/u405_v9/sp_$x.inp > sp_$x.out 2>&1
  echo "$x exit: $?"
done
grep -E "FINAL SINGLE POINT ENERGY|TERMINATED NORMALLY" sp_octanol_*.out sp_water_La_LII.out | tail -12
