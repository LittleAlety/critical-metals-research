#!/bin/bash
#SBATCH --partition=hpxg
#SBATCH --job-name=u405_solv
#SBATCH --nodes=1
#SBATCH --ntasks-per-node=8
#SBATCH --time=24:00:00
#SBATCH --output=%x-%j.out
module load openmpi/5.0
source $HOME/project/soft/orca/env.sh
cd "$HOME/project/u405_v9" || exit 1
"$ORCA_DIR/orca" /home/pengqihang/project/u405_v9/sp_water_La_LI.inp > sp_water_La_LI.out 2>&1
echo "water_La_LI exit: $?"
"$ORCA_DIR/orca" /home/pengqihang/project/u405_v9/sp_water_La_LII.inp > sp_water_La_LII.out 2>&1
echo "water_La_LII exit: $?"
"$ORCA_DIR/orca" /home/pengqihang/project/u405_v9/sp_water_Lu_LI.inp > sp_water_Lu_LI.out 2>&1
echo "water_Lu_LI exit: $?"
"$ORCA_DIR/orca" /home/pengqihang/project/u405_v9/sp_water_Lu_LII.inp > sp_water_Lu_LII.out 2>&1
echo "water_Lu_LII exit: $?"
"$ORCA_DIR/orca" /home/pengqihang/project/u405_v9/sp_octanol_La_LI.inp > sp_octanol_La_LI.out 2>&1
echo "octanol_La_LI exit: $?"
"$ORCA_DIR/orca" /home/pengqihang/project/u405_v9/sp_octanol_La_LII.inp > sp_octanol_La_LII.out 2>&1
echo "octanol_La_LII exit: $?"
"$ORCA_DIR/orca" /home/pengqihang/project/u405_v9/sp_octanol_Lu_LI.inp > sp_octanol_Lu_LI.out 2>&1
echo "octanol_Lu_LI exit: $?"
"$ORCA_DIR/orca" /home/pengqihang/project/u405_v9/sp_octanol_Lu_LII.inp > sp_octanol_Lu_LII.out 2>&1
echo "octanol_Lu_LII exit: $?"
"$ORCA_DIR/orca" /home/pengqihang/project/u405_v9/sp_toluene_La_LI.inp > sp_toluene_La_LI.out 2>&1
echo "toluene_La_LI exit: $?"
"$ORCA_DIR/orca" /home/pengqihang/project/u405_v9/sp_toluene_La_LII.inp > sp_toluene_La_LII.out 2>&1
echo "toluene_La_LII exit: $?"
"$ORCA_DIR/orca" /home/pengqihang/project/u405_v9/sp_toluene_Lu_LI.inp > sp_toluene_Lu_LI.out 2>&1
echo "toluene_Lu_LI exit: $?"
"$ORCA_DIR/orca" /home/pengqihang/project/u405_v9/sp_toluene_Lu_LII.inp > sp_toluene_Lu_LII.out 2>&1
echo "toluene_Lu_LII exit: $?"
grep -E 'FINAL SINGLE POINT ENERGY|TERMINATED NORMALLY' sp_*water*.out sp_*octanol*.out sp_*toluene*.out | tail -30
