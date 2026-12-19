#!/usr/bin/env python
"""Prepare only incomplete WP030 states for recovery from last geometry."""
from __future__ import annotations
import json, os
HERE=os.path.dirname(os.path.abspath(__file__))
REPO=os.path.abspath(os.path.join(HERE,"..",".."))
STRUCT=os.path.join(REPO,"structures","ct_sccs_v1","WP030")
OUT=os.path.join(REPO,"calculations","ct_sccs_v1","WP030")
STATES=[
 ("seed_20261219_La_LI","seed_20261219_La_LI_unconverged.xyz"),
 ("seed_20261219_Lu_LI","seed_20261219_Lu_LI_unconverged.xyz"),
 ("seed_20261219_Lu_LII","seed_20261219/Lu_LII.xyz"),
 ("seed_20261220_La_LI","seed_20261220/La_LI.xyz"),
 ("seed_20261220_La_LII","seed_20261220/La_LII.xyz"),
 ("seed_20261220_Lu_LI","seed_20261220/Lu_LI.xyz"),
 ("seed_20261220_Lu_LII","seed_20261220/Lu_LII.xyz"),
]
def main():
 os.makedirs(OUT,exist_ok=True)
 lines=["#!/bin/bash","#SBATCH --partition=hpxg","#SBATCH --job-name=u405_mseed_r2","#SBATCH --nodes=1","#SBATCH --ntasks-per-node=8","#SBATCH --time=24:00:00","#SBATCH --output=%x-%j.out","module load openmpi/5.0","source $HOME/project/soft/orca/env.sh",'cd "$HOME/project/u405_v9" || exit 1']
 valid=[]
 for name,rel in STATES:
  src=os.path.join(STRUCT,rel)
  if not os.path.exists(src):
   print("MISSING",src); continue
  # Copy last coordinates into a uniquely named xyz.
  with open(src,encoding='utf-8') as f: txt=f.read()
  xyz=os.path.join(OUT,name+".xyz")
  with open(xyz,'w',encoding='utf-8') as f:f.write(txt)
  inp=os.path.join(OUT,name+".inp")
  with open(inp,'w',encoding='utf-8') as f:
   f.write(f"! PBE def2-SVP def2/J RIJCOSX TightSCF Opt\n%pal nprocs 8 end\n%maxcore 1800\n%geom\n MaxIter 200\nend\n* xyzfile 0 1 {name}.xyz\n")
  lines += [f'"$ORCA_DIR/orca" /home/pengqihang/project/u405_v9/{name}.inp > {name}.out 2>&1',f'echo "{name} exit: $?"']
  valid.append(name)
 with open(os.path.join(OUT,"u405_mseed_r2.sbatch"),'w') as f:f.write("\n".join(lines)+"\n")
 print(json.dumps({"prepared":valid},indent=2))
if __name__=="__main__":main()
