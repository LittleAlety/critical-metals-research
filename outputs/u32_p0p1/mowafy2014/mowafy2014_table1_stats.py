#!/usr/bin/env python3
"""Descriptive statistics for Mowafy & Mohamed (2014) Table 1.
Reads the manually transcribed table CSV; does not infer missing SD/SE.
Requires pandas, numpy, scipy.
"""
import argparse, json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import spearmanr, kendalltau

p=argparse.ArgumentParser(); p.add_argument("csv",type=Path); p.add_argument("--out",type=Path,default=Path("mowafy2014_table1_stats.json")); a=p.parse_args()
df=pd.read_csv(a.csv)
metals=["La","Nd","Sm","Eu","Gd","Dy","Er","Lu"]
Z={"La":57,"Nd":60,"Sm":62,"Eu":63,"Gd":64,"Dy":66,"Er":68,"Lu":71}
wide=df.pivot(index="ligand",columns="metal",values="distribution_ratio_D").loc[:,metals]
log=np.log10(wide); ligand_stats={}
for ligand,row in wide.iterrows():
    sp=spearmanr([Z[m] for m in metals],row.values).statistic
    kt=kendalltau([Z[m] for m in metals],row.values).statistic
    ligand_stats[ligand]={"spearman_rho_vs_atomic_number":round(float(sp),4),"kendall_tau_vs_atomic_number":round(float(kt),4)}
Y=log.values; grand=float(Y.mean()); rowmean=Y.mean(axis=1,keepdims=True); colmean=Y.mean(axis=0,keepdims=True)
ss_total=float(((Y-grand)**2).sum()); ss_lig=float(Y.shape[1]*((rowmean-grand)**2).sum()); ss_metal=float(Y.shape[0]*((colmean-grand)**2).sum())
res=Y-rowmean-colmean+grand; ss_inter=float((res**2).sum())
cor=[]
for i,l1 in enumerate(wide.index):
    for l2 in wide.index[i+1:]: cor.append(float(spearmanr(wide.loc[l1],wide.loc[l2]).statistic))
metal_means={m:round(float(v),4) for m,v in zip(metals,log.mean(axis=0).values)}
result={"source_doi":"10.1016/j.seppur.2014.03.005","table":"Table 1","n_ligands":int(wide.shape[0]),"n_metals":int(wide.shape[1]),"n_cells":int(wide.size),
"conditions":{"HNO3_M":1.5,"ligand_concentration_M":0.1,"diluent":"toluene","temperature_C":"25 ± 0.5"},
"ligand_profile_rank_stats":ligand_stats,
"pairwise_ligand_profile_spearman":{"n_pairs":len(cor),"mean":round(float(np.mean(cor)),4),"median":round(float(np.median(cor)),4),"min":round(float(np.min(cor)),4),"max":round(float(np.max(cor)),4)},
"mean_log10D_by_metal":metal_means,
"two_way_additive_decomposition_log10D":{"SS_total":round(ss_total,6),"SS_ligand":round(ss_lig,6),"SS_metal":round(ss_metal,6),"SS_interaction_residual":round(ss_inter,6),
"fraction_ligand":round(ss_lig/ss_total,6),"fraction_metal":round(ss_metal/ss_total,6),"fraction_interaction_residual":round(ss_inter/ss_total,6),
"interpretation":"Descriptive decomposition only; no replicate-level error term or inferential p-values"},
"caveats":["Table 1 contains no replicate-level SD/SE.","Single source and one fixed condition; not external validation.","The article prose duplicates the DMDODGA sequence under DIBDODGA and omits/misorders some D2EHDODGA ordering; Table 1 cells are used as the primary transcription."]}
a.out.write_text(json.dumps(result,indent=2),encoding="utf-8"); print(json.dumps(result,indent=2))
