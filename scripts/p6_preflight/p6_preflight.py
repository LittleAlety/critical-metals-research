import json, math, sys
import numpy as np
from rdkit import Chem, rdBase
from rdkit.Chem import AllChem, rdMolDescriptors
SMILES={'LI':'CCCCCCCCN(C)C(=O)COCC(=O)N(C)CCCCCCCC','LII':'CN(C)C(=O)COCC(=O)N(CCCCCCCC)CCCCCCCC'}
SEEDS=[13061,13063]; N=int(sys.argv[1]) if len(sys.argv)>1 else 16; RADII=[2.3,2.4,2.5,2.6]; RT=0.00198720425864*298.15
out={'rdkit':rdBase.rdkitVersion,'scope':'Known-target free-ligand gas-phase geometry preflight only; ETKDG proposals are not a thermodynamic ensemble; no metal or solvent; no D data.','seeds':SEEDS,'requested_per_seed':N,'radius_grid_A':RADII,'results':{}}
for name,smi in SMILES.items():
 m0=Chem.MolFromSmiles(smi); m=Chem.AddHs(m0)
 assert rdMolDescriptors.CalcMolFormula(m0)=='C22H44N2O3'
 oxy=[a.GetIdx() for a in m.GetAtoms() if a.GetAtomicNum()==8]; assert len(oxy)==3
 res=[]
 for seed in SEEDS:
  m.RemoveAllConformers(); p=AllChem.ETKDGv3(); p.randomSeed=seed;p.numThreads=4;p.pruneRmsThresh=-1
  ids=list(AllChem.EmbedMultipleConfs(m,numConfs=N,params=p)); opt=AllChem.MMFFOptimizeMoleculeConfs(m,numThreads=4,maxIters=1000,mmffVariant='MMFF94s')
  rows=[]
  for cid,(status,e) in zip(ids,opt):
   if status!=0 or not math.isfinite(e):continue
   x=m.GetConformer(cid).GetPositions()[oxy]; a,b,c=[np.linalg.norm(x[i]-x[j]) for i,j in [(0,1),(0,2),(1,2)]]; area=np.linalg.norm(np.cross(x[1]-x[0],x[2]-x[0]))/2
   R=float(a*b*c/(4*area)) if area>1e-12 else None
   rows.append({'id':int(cid),'energy_kcal_mol':float(e),'circumradius_A':R,'OO_A':[float(a),float(b),float(c)]})
  energies=np.array([r['energy_kcal_mol'] for r in rows]); w=np.exp(-(energies-min(energies))/RT);w/=sum(w)
  res.append({'seed':seed,'embedded':len(ids),'converged':len(rows),'energy_min_kcal_mol':float(min(energies)),'proxy_counts':{str(r):sum(x['circumradius_A'] is not None and x['circumradius_A']<=r for x in rows) for r in RADII},'proposal_weight_ESS':float(1/sum(w*w)),'proposal_weighted_proxy':{str(r):float(sum(v for v,x in zip(w,rows) if x['circumradius_A'] is not None and x['circumradius_A']<=r)) for r in RADII},'conformers':rows})
 out['results'][name]={'smiles':Chem.MolToSmiles(m0),'formula':rdMolDescriptors.CalcMolFormula(m0),'runs':res}
print(json.dumps(out,indent=2,allow_nan=False))
