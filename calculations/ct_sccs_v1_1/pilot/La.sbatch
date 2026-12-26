#!/bin/bash
#SBATCH --partition=hpxg
#SBATCH --job-name=ct11_pilot_La
#SBATCH --nodes=1
#SBATCH --ntasks-per-node=4
#SBATCH --time=00:30:00
#SBATCH --output=%x-%j.out
set -u
module load openmpi/5.0
source $HOME/project/soft/orca7/env.sh
cd /home/pengqihang/project/ct_sccs_v1_1/pilot_La || exit 1
/usr/bin/time -v "$ORCA_DIR/orca" La_LI_ML3_outer_v0.inp > La_LI_ML3_outer_v0.out 2> La_LI_ML3_outer_v0.timing.txt
pilot_exit=$?
echo "ORCA_EXIT_CODE=$pilot_exit"
exit "$pilot_exit"
