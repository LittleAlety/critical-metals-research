# -*- coding: utf-8 -*-
"""C220 LODO预测可用信息审计：组内demean的测试指标是否可部署。

CALIBER_CARD
1. 量：logD相对DOI×metal×acid组均值的残差，以及DOI留出预测误差。
2. 方向：绝对误差越低越好。
3. 符号：log10 D，有机/水相分配比。
4. 统计：对每个组按配体中位数；LODO。比较(a)测试组也demean，(b)仅训练组中心化参数，
   (c)组内排序/中心化残差预测。指出新DOI组均值未知时不可能预测绝对logD。
5. 来源：同修正合并工作簿。
6. 独立n：DOI文献簇。
7. 阈值：报告部署性边界与MAE；不作显著性检验。
可复现：python scripts/c220_lodo_predictability.py
"""
import collections,math,statistics,openpyxl
import numpy as np
from rdkit import Chem,RDLogger
from rdkit.Chem import Descriptors
RDLogger.DisableLog('rdApp.*')
XLSX=r'C:/Users/Little Alety/Downloads/稀土溶剂萃取数据_文献修正合并版.xlsx'
L={'La','Ce','Pr','Nd','Sm','Eu','Gd','Tb','Dy','Ho','Er','Tm','Yb','Lu'}
N=['MolWt','MolLogP','TPSA','NumHDonors','NumHAcceptors','NumRotatableBonds','RingCount','FractionCSP3','nO','nN','nS','nP','nC','fr_amide','n_ether']
A=Chem.MolFromSmarts('[NX3][CX3](=[OX1])'); E=Chem.MolFromSmarts('[OD2]([#6])[#6]'); ES=Chem.MolFromSmarts('[CX3](=O)[OX2H0][#6]'); AN=Chem.MolFromSmarts('[CX3](=O)[OX2][CX3](=O)')
def s(v):return '' if v is None else str(v).strip()
def main():
 wb=openpyxl.load_workbook(XLSX,read_only=True);ws=wb['修正后数据'];it=ws.iter_rows(values_only=True);h=list(next(it));ix={n:i for i,n in enumerate(h)};cache={};raw=[]
 for r in it:
  if r[ix['exp_id']] is None or s(r[ix['Metal_Name']]) not in L:continue
  try:d=float(s(r[ix['obsDvaluesValue']]))
  except:continue
  if d<1e-12:continue
  sm=s(r[ix['配体SMILES_修正后']]);
  if sm not in cache:
   m=Chem.MolFromSmiles(sm) if sm else None
   if m:
    et=0 if m.HasSubstructMatch(ES) or m.HasSubstructMatch(AN) else len(m.GetSubstructMatches(E))
    cache[sm]=[Descriptors.MolWt(m),Descriptors.MolLogP(m),Descriptors.TPSA(m),Descriptors.NumHDonors(m),Descriptors.NumHAcceptors(m),Descriptors.NumRotatableBonds(m),Descriptors.RingCount(m),Descriptors.FractionCSP3(m),sum(a.GetSymbol()=='O' for a in m.GetAtoms()),sum(a.GetSymbol()=='N' for a in m.GetAtoms()),sum(a.GetSymbol()=='S' for a in m.GetAtoms()),sum(a.GetSymbol()=='P' for a in m.GetAtoms()),sum(a.GetSymbol()=='C' for a in m.GetAtoms()),len(m.GetSubstructMatches(A)),et]
   else:cache[sm]=None
  if cache[sm] is None:continue
  doi=s(r[ix['DOI_修正后']]) or '<MISSING>'; key=(doi,s(r[ix['Metal_Name']]),s(r[ix['Acid_Concentration_M']]))
  raw.append((key,s(r[ix['Extractant_Name']]),sm,math.log10(d),cache[sm]))
 wb.close()
 # Group summaries by actual ligand name, matching C220 response unit
 gr=collections.defaultdict(list)
 for k,lig,sm,ld,x in raw:gr[(k,lig)].append((ld,x,sm))
 by_group=collections.defaultdict(list)
 for (k,lig),vals in gr.items():by_group[k].append((lig,statistics.median(v[0] for v in vals),np.median(np.array([v[1] for v in vals]),axis=0),len(vals)))
 eligible=[]
 for k,v in by_group.items():
  if len(v)>=2 and len({round(float(x[2][0]),3) for x in v})>=2:eligible.append((k,v))
 dois=sorted({k[0] for k,v in eligible}); print('eligible groups',len(eligible),'DOI',len(dois),'ligand obs',sum(len(v) for k,v in eligible))
 # Target is within-group centered residual. Deployment caveat: group mean unknown on new DOI.
 # For each held DOI fit structure -> within group residual on train; test demeaned score uses held-group means (conditional diagnostic only).
 # More deployable target: predict absolute y without held DOI group centering using DOI×metal×acid training means? Not possible unseen DOI; evaluate residual around ligand-derived baseline only with no target means.
 cond_model=[]; cond_base=[]; naive_model=[]; naive_base=[]
 for d in dois:
  train=[]; test=[]
  for k,recs in eligible:
   xx=[]
   xm=np.mean([r[2] for r in recs],axis=0); ym=np.mean([r[1] for r in recs])
   for lig,y,x,nr in recs:xx.append((x-xm,y-ym))
   (test if k[0]==d else train).extend(xx)
  if len(train)<50 or not test:continue
  Xtr=np.array([a for a,b in train]); ytr=np.array([b for a,b in train]); Xte=np.array([a for a,b in test]); yte=np.array([b for a,b in test])
  keep=np.std(Xtr,axis=0)>1e-12;Xtr=Xtr[:,keep];Xte=Xte[:,keep]
  b=np.linalg.lstsq(Xtr,ytr,rcond=None)[0]
  cond_model.append(float(np.mean(np.abs(yte-Xte@b))));cond_base.append(float(np.mean(np.abs(yte))))
  # no test centering: use within training residual mean=0 as baseline; test absolute logD cannot be generated because group intercept unknown
 print('LODO conditional within-group residual: folds',len(cond_model))
 print('  model median/mean',statistics.median(cond_model),statistics.mean(cond_model))
 print('  zero residual baseline median/mean',statistics.median(cond_base),statistics.mean(cond_base),'model wins',sum(a<b for a,b in zip(cond_model,cond_base)))
 print('DEPLOYABILITY: New-DOI group mean logD is not available at prediction time. Therefore this scores conditional residual interpolation, not absolute logD prediction.')
 print('No leave-one-DOI test can infer a held-out DOI×metal×acid intercept from training without an external calibration measurement or hierarchical prior.')
if __name__=='__main__':main()
