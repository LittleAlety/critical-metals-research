#!/bin/bash
#SBATCH --partition=hpxg
#SBATCH --job-name=u405_freq
#SBATCH --nodes=1
#SBATCH --ntasks-per-node=8
#SBATCH --time=24:00:00
#SBATCH --output=%x-%j.out
module load openmpi/5.0
source $HOME/project/soft/orca/env.sh
cd "$HOME/project/u405_v9" || exit 1
for s in La_LI_restart La_LII Lu_LI Lu_LII; do
  f=$(echo $s | sed 's/_restart//')
  "$ORCA_DIR/orca" /home/pengqihang/project/u405_v9/freq_$f.inp > freq_$f.out 2>&1
  echo "$f exit: $?"
done
grep -E "FINAL SINGLE POINT ENERGY|TERMINATED NORMALLY" freq_*.out | tail -8
