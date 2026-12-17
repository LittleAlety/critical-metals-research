#!/bin/bash
#SBATCH --partition=hpxg
#SBATCH --job-name=u405_basis
#SBATCH --nodes=1
#SBATCH --ntasks-per-node=8
#SBATCH --time=24:00:00
#SBATCH --output=%x-%j.out
module load openmpi/5.0
source $HOME/project/soft/orca/env.sh
cd "$HOME/project/u405_v9" || exit 1
"$ORCA_DIR/orca" /home/pengqihang/project/u405_v9/sp_svp_La_LI.inp > sp_svp_La_LI.out 2>&1
echo "svp_La_LI exit: $?"
"$ORCA_DIR/orca" /home/pengqihang/project/u405_v9/sp_svp_La_LII.inp > sp_svp_La_LII.out 2>&1
echo "svp_La_LII exit: $?"
"$ORCA_DIR/orca" /home/pengqihang/project/u405_v9/sp_svp_Lu_LI.inp > sp_svp_Lu_LI.out 2>&1
echo "svp_Lu_LI exit: $?"
"$ORCA_DIR/orca" /home/pengqihang/project/u405_v9/sp_svp_Lu_LII.inp > sp_svp_Lu_LII.out 2>&1
echo "svp_Lu_LII exit: $?"
"$ORCA_DIR/orca" /home/pengqihang/project/u405_v9/sp_tzvp_La_LI.inp > sp_tzvp_La_LI.out 2>&1
echo "tzvp_La_LI exit: $?"
"$ORCA_DIR/orca" /home/pengqihang/project/u405_v9/sp_tzvp_La_LII.inp > sp_tzvp_La_LII.out 2>&1
echo "tzvp_La_LII exit: $?"
"$ORCA_DIR/orca" /home/pengqihang/project/u405_v9/sp_tzvp_Lu_LI.inp > sp_tzvp_Lu_LI.out 2>&1
echo "tzvp_Lu_LI exit: $?"
"$ORCA_DIR/orca" /home/pengqihang/project/u405_v9/sp_tzvp_Lu_LII.inp > sp_tzvp_Lu_LII.out 2>&1
echo "tzvp_Lu_LII exit: $?"
"$ORCA_DIR/orca" /home/pengqihang/project/u405_v9/sp_tzvpp_La_LI.inp > sp_tzvpp_La_LI.out 2>&1
echo "tzvpp_La_LI exit: $?"
"$ORCA_DIR/orca" /home/pengqihang/project/u405_v9/sp_tzvpp_La_LII.inp > sp_tzvpp_La_LII.out 2>&1
echo "tzvpp_La_LII exit: $?"
"$ORCA_DIR/orca" /home/pengqihang/project/u405_v9/sp_tzvpp_Lu_LI.inp > sp_tzvpp_Lu_LI.out 2>&1
echo "tzvpp_Lu_LI exit: $?"
"$ORCA_DIR/orca" /home/pengqihang/project/u405_v9/sp_tzvpp_Lu_LII.inp > sp_tzvpp_Lu_LII.out 2>&1
echo "tzvpp_Lu_LII exit: $?"
"$ORCA_DIR/orca" /home/pengqihang/project/u405_v9/sp_svp_d3bj_La_LI.inp > sp_svp_d3bj_La_LI.out 2>&1
echo "svp_d3bj_La_LI exit: $?"
"$ORCA_DIR/orca" /home/pengqihang/project/u405_v9/sp_svp_d3bj_La_LII.inp > sp_svp_d3bj_La_LII.out 2>&1
echo "svp_d3bj_La_LII exit: $?"
"$ORCA_DIR/orca" /home/pengqihang/project/u405_v9/sp_svp_d3bj_Lu_LI.inp > sp_svp_d3bj_Lu_LI.out 2>&1
echo "svp_d3bj_Lu_LI exit: $?"
"$ORCA_DIR/orca" /home/pengqihang/project/u405_v9/sp_svp_d3bj_Lu_LII.inp > sp_svp_d3bj_Lu_LII.out 2>&1
echo "svp_d3bj_Lu_LII exit: $?"
"$ORCA_DIR/orca" /home/pengqihang/project/u405_v9/sp_tzvp_d3bj_La_LI.inp > sp_tzvp_d3bj_La_LI.out 2>&1
echo "tzvp_d3bj_La_LI exit: $?"
"$ORCA_DIR/orca" /home/pengqihang/project/u405_v9/sp_tzvp_d3bj_La_LII.inp > sp_tzvp_d3bj_La_LII.out 2>&1
echo "tzvp_d3bj_La_LII exit: $?"
"$ORCA_DIR/orca" /home/pengqihang/project/u405_v9/sp_tzvp_d3bj_Lu_LI.inp > sp_tzvp_d3bj_Lu_LI.out 2>&1
echo "tzvp_d3bj_Lu_LI exit: $?"
"$ORCA_DIR/orca" /home/pengqihang/project/u405_v9/sp_tzvp_d3bj_Lu_LII.inp > sp_tzvp_d3bj_Lu_LII.out 2>&1
echo "tzvp_d3bj_Lu_LII exit: $?"
grep -E 'FINAL SINGLE POINT ENERGY|TERMINATED NORMALLY' sp_*.out | tail -40
