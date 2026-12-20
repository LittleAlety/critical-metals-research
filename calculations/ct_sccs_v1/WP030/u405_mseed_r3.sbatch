#!/bin/bash
#SBATCH --partition=hpxg
#SBATCH --job-name=u405_mseed_r3
#SBATCH --nodes=1
#SBATCH --ntasks-per-node=8
#SBATCH --time=24:00:00
#SBATCH --output=%x-%j.out
module load openmpi/5.0
source $HOME/project/soft/orca/env.sh
cd "$HOME/project/u405_v9" || exit 1
"$ORCA_DIR/orca" /home/pengqihang/project/u405_v9/r3_La_LII.inp > r3_La_LII.out 2>&1
echo "r3_La_LII exit: $?"
"$ORCA_DIR/orca" /home/pengqihang/project/u405_v9/r3_Lu_LI.inp > r3_Lu_LI.out 2>&1
echo "r3_Lu_LI exit: $?"
"$ORCA_DIR/orca" /home/pengqihang/project/u405_v9/r3_Lu_LII.inp > r3_Lu_LII.out 2>&1
echo "r3_Lu_LII exit: $?"
