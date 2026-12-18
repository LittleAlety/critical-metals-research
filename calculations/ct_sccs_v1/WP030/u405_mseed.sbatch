#!/bin/bash
#SBATCH --partition=hpxg
#SBATCH --job-name=u405_mseed
#SBATCH --nodes=1
#SBATCH --ntasks-per-node=8
#SBATCH --time=24:00:00
#SBATCH --output=%x-%j.out
module load openmpi/5.0
source $HOME/project/soft/orca/env.sh
cd "$HOME/project/u405_v9" || exit 1
"$ORCA_DIR/orca" /home/pengqihang/project/u405_v9/seed_20261218_La_LI.inp > seed_20261218_La_LI.out 2>&1
echo "seed_20261218_La_LI exit: $?"
"$ORCA_DIR/orca" /home/pengqihang/project/u405_v9/seed_20261218_La_LII.inp > seed_20261218_La_LII.out 2>&1
echo "seed_20261218_La_LII exit: $?"
"$ORCA_DIR/orca" /home/pengqihang/project/u405_v9/seed_20261218_Lu_LI.inp > seed_20261218_Lu_LI.out 2>&1
echo "seed_20261218_Lu_LI exit: $?"
"$ORCA_DIR/orca" /home/pengqihang/project/u405_v9/seed_20261218_Lu_LII.inp > seed_20261218_Lu_LII.out 2>&1
echo "seed_20261218_Lu_LII exit: $?"
"$ORCA_DIR/orca" /home/pengqihang/project/u405_v9/seed_20261219_La_LI.inp > seed_20261219_La_LI.out 2>&1
echo "seed_20261219_La_LI exit: $?"
"$ORCA_DIR/orca" /home/pengqihang/project/u405_v9/seed_20261219_La_LII.inp > seed_20261219_La_LII.out 2>&1
echo "seed_20261219_La_LII exit: $?"
"$ORCA_DIR/orca" /home/pengqihang/project/u405_v9/seed_20261219_Lu_LI.inp > seed_20261219_Lu_LI.out 2>&1
echo "seed_20261219_Lu_LI exit: $?"
"$ORCA_DIR/orca" /home/pengqihang/project/u405_v9/seed_20261219_Lu_LII.inp > seed_20261219_Lu_LII.out 2>&1
echo "seed_20261219_Lu_LII exit: $?"
"$ORCA_DIR/orca" /home/pengqihang/project/u405_v9/seed_20261220_La_LI.inp > seed_20261220_La_LI.out 2>&1
echo "seed_20261220_La_LI exit: $?"
"$ORCA_DIR/orca" /home/pengqihang/project/u405_v9/seed_20261220_La_LII.inp > seed_20261220_La_LII.out 2>&1
echo "seed_20261220_La_LII exit: $?"
"$ORCA_DIR/orca" /home/pengqihang/project/u405_v9/seed_20261220_Lu_LI.inp > seed_20261220_Lu_LI.out 2>&1
echo "seed_20261220_Lu_LI exit: $?"
"$ORCA_DIR/orca" /home/pengqihang/project/u405_v9/seed_20261220_Lu_LII.inp > seed_20261220_Lu_LII.out 2>&1
echo "seed_20261220_Lu_LII exit: $?"
grep -E "FINAL SINGLE POINT ENERGY|HURRAY" *.out | tail -60
