# -*- coding: utf-8 -*-
"""C220影响诊断：逐一剔除DOI的n_ether系数与条件变异来源。
CALIBER_CARD：量=组内中心化结构系数；方向同C220；log10 D；OLS系数+DOI jackknife；
来源=修正合并工作簿；独立n=文献DOI；阈值=仅报告敏感性，不作因果判断。
可复现：python scripts/c220_influence_audit.py
"""
import collections,io,math,os,statistics,sys
import numpy as np,openpyxl
from rdkit import Chem,RDLogger
from rdkit.Chem import Descriptors
RDLogger.DisableLog('rdApp.*')
XLSX=r'C:/Users/Little Alety/Downloads/稀土溶剂萃取数据_文献修正合并版.xlsx'
LANTH={'La','Ce','Pr','Nd','Sm','Eu','Gd','Tb','Dy','Ho','Er','Tm','Yb','Lu'}
AM=Chem.MolFromSmarts('[NX3][CX3](=[OX1])'); ET=Chem.MolFromSmarts('[OD2]([#6])[#6]'); ES=Chem.MolFromSmarts('[CX3](=O)[OX2H0][#6]'); AN=Chem.MolFromSmarts('[CX3](=O)[OX2][CX3](=O)')
def s(v): return '' if v is None else str(v).strip()
def smidesc(sm):
 m=Chem.MolFromSmiles(sm)
 if m is None:return None
 ether=0 if m.HasSubstructMatch(ES) or m.HasSubstructMatch(AN) else len(m.GetSubstructMatches(ET))
 return {'n_ether':ether,'MolWt':Descriptors.MolWt(m),'MolLogP':Descriptors.MolLogP(m),'FractionCSP3':Descriptors.FractionCSP3(m),'nN':sum(a.GetSymbol()=='N' for a in m.GetAtoms()),'nO':sum(a.GetSymbol()=='O' for a in m.GetAtoms()),'nC':sum(a.GetSymbol()=='C' for a in m.GetAtoms()),'fr_amide':len(m.GetSubstructMatches(AM)),'NumRotatableBonds':Descriptors.NumRotatableBonds(m)}
def main():
 wb=openpyxl.load_workbook(XLSX,read_only=True); ws=wb['修正后数据']; it=ws.iter_rows(values_only=True); h=list(next(it)); ix={n:i for i,n in enumerate(h)}; cache={}; rows=[]
 for r in it:
  if r[ix['exp_id']] is None or s(r[ix['Metal_Name']]) not in LANTH: continue
  try:d=float(s(r[ix['obsDvaluesValue']]))
  except:continue
  if d<1e-12:continue
  sm=s(r[ix['配体SMILES_修正后']]);
  if sm not in cache:cache[sm]=smidesc(sm)
  if not cache[sm]:continue
  doi=s(r[ix['DOI_修正后']]); doi=doi or '<MISSING>'
  rows.append({'doi':doi,'metal':s(r[ix['Metal_Name']]),'acid':s(r[ix['Acid_Concentration_M']]) or '<MISSING>',
   'solvent':s(r[ix['Solvent_Name']]) or '<MISSING>','temp':(s(r[ix['obsTempsValue']]) or '<MISSING>')+':'+(s(r[ix['obsTempUnit']]) or '<MISSING>'),
   'ligconc':s(r[ix['Extractant_Concentration_M']]) or '<MISSING>','lig':s(r[ix['Extractant_Name']]),'logD':math.log10(d),**cache[sm]})
 wb.close()
 features=['n_ether','MolWt','MolLogP','FractionCSP3','nN','nO','nC','fr_amide','NumRotatableBonds']
 def build(sub,keys):
  groups=collections.defaultdict(lambda:collections.defaultdict(list))
  for r in sub:groups[tuple(r[k] for k in keys)][r['lig']].append(r)
  obs=[]; meta=[]
  for key,ligs in groups.items():
   rec=[]
   for lig,rr in ligs.items():
    rec.append({'lig':lig,**{f:statistics.median(x[f] for x in rr) for f in features},'y':statistics.median(x['logD'] for x in rr),'doi':rr[0]['doi']})
   if len(rec)<2 or len({round(x['MolWt'],4) for x in rec})<2:continue
   xm={f:statistics.mean(x[f] for x in rec) for f in features}; ym=statistics.mean(x['y'] for x in rec)
   for x in rec:obs.append({**{f:x[f]-xm[f] for f in features},'y':x['y']-ym,'doi':x['doi']});meta.append((key,rec))
  return obs,meta
 def model(obs):
  if not obs:return None
  X=np.array([[o[f] for f in features] for o in obs]); y=np.array([o['y'] for o in obs]); keep=np.std(X,axis=0)>1e-12; names=[f for f,k in zip(features,keep) if k]; X=X[:,keep]
  b=np.linalg.lstsq(X,y,rcond=None)[0]; res=y-X@b; n,p=X.shape; cls=np.array([o['doi'] for o in obs]); G=len(set(cls)); bread=np.linalg.pinv(X.T@X); meat=np.zeros((p,p))
  for c in set(cls):
   z=cls==c; v=X[z].T@res[z]; meat+=np.outer(v,v)
  cov=(G/(G-1))*((n-1)/max(n-p,1))*bread@meat@bread if G>1 else bread*float('nan')
  se=np.sqrt(np.maximum(np.diag(cov),0)); i=names.index('n_ether') if 'n_ether' in names else None
  return (b[i],se[i],n,G,len(names),names) if i is not None else None
 specs=[('base',['doi','metal','acid']),('strict',['doi','metal','acid','solvent','temp','ligconc'])]
 print('Input rows',len(rows),'DOI',len(set(x['doi'] for x in rows)))
 for label,keys in specs:
  obs,_=build(rows,keys); res=model(obs); print('\n',label,'groups/DOI-level obs/DOI clusters',res[2],res[2],res[3],'p',res[4]); print('n_ether beta/CR1 SE/t',res[0],res[1],res[0]/res[1])
  vals=[]
  for d in sorted({o['doi'] for o in obs}):
   z=[o for o in obs if o['doi']!=d]; m=model(z)
   if m:vals.append((d,m[0],m[1],m[0]/m[1]))
  print('jackknife beta range',min(x[1] for x in vals),max(x[1] for x in vals),'positive',sum(x[1]>0 for x in vals),'negative',sum(x[1]<0 for x in vals))
  print('largest absolute beta shifts:')
  for x in sorted(vals,key=lambda x:-abs(x[1]-res[0]))[:8]:print(' ',x)
 # condition heterogeneity among ligand pairs inside original DOI-metal-acid groups
 groups=collections.defaultdict(list)
 for r in rows:groups[(r['doi'],r['metal'],r['acid'])].append(r)
 usable=[]
 for k,rr in groups.items():
  ligs={r['lig'] for r in rr}
  if len(ligs)<2:continue
  # condition change between different ligand records
  sub=collections.defaultdict(set)
  for r in rr:
   for f in ['solvent','temp','ligconc']:sub[f].add(r[f])
  usable.append((k,sub))
 print('\nOriginal groups with >=2 ligand names:',len(usable))
 for f in ['solvent','temp','ligconc']:
  nv=sum(len(sub[f])>1 for _,sub in usable)
  print(f,'varying groups',nv,'/',len(usable))
 # Save concise jackknife
 out=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'outputs','c220','C220_DOI_JACKKNIFE.csv')
 import csv
 # rerun strict values
 obs,_=build(rows,specs[1][1]); res=model(obs); vals=[]
 for d in sorted({o['doi'] for o in obs}):
  m=model([o for o in obs if o['doi']!=d]); vals.append({'excluded_doi':d,'n_ether_beta':m[0],'CR1_se':m[1],'t':m[0]/m[1]})
 with io.open(out,'w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(vals[0]));w.writeheader();w.writerows(vals)
 print('\nsaved',out)
if __name__=='__main__':main()
