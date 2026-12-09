# -*- coding: utf-8 -*-
"""C220稳健性审计：DOI聚类稳健推断与更严格条件控制。

CALIBER_CARD
1. 量：目标 logD=log10(D)；结构描述符为固定的15个RDKit描述符。
2. 方向：组内中心化后回归系数；正值表示描述符增大与logD增大相关。
3. 符号：D为有机/水相分配比，log10；不取绝对值、不反转。
4. 统计：复现原组法；DOI聚类CR1 sandwich SE（small-sample t, G-1 df）；
   更严格的组键加入溶剂、温度、配体浓度、相比、modifier；另报剔除CORDIS。
   DOI为聚类独立单位；不把行级数当独立n。探索分析，不作因果解释。
5. 来源：修正合并工作簿「修正后数据」；SMILES由RDKit解析。
6. 独立n：DOI簇数；所有模型同时报组数与簇数。
7. 阈值：描述符族15项Holm校正p<0.05；仅作探索性筛查。

可复现：python scripts/c220_cluster_robustness.py
"""
import collections, csv, io, math, os, statistics, sys
import numpy as np
import openpyxl
from rdkit import Chem, RDLogger
from rdkit.Chem import Descriptors
RDLogger.DisableLog('rdApp.*')
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
XLSX=r'C:/Users/Little Alety/Downloads/稀土溶剂萃取数据_文献修正合并版.xlsx'
OUT=os.path.join(ROOT,'outputs','c220','C220_ROBUSTNESS.csv')
LANTH={'La','Ce','Pr','Nd','Sm','Eu','Gd','Tb','Dy','Ho','Er','Tm','Yb','Lu'}
SMARTS_AMIDE=Chem.MolFromSmarts('[NX3][CX3](=[OX1])')
SMARTS_ETHER=Chem.MolFromSmarts('[OD2]([#6])[#6]')
SMARTS_ESTER=Chem.MolFromSmarts('[CX3](=O)[OX2H0][#6]')
SMARTS_ANH=Chem.MolFromSmarts('[CX3](=O)[OX2][CX3](=O)')

def s(v): return '' if v is None else str(v).strip()
def norm(v):
    x=s(v)
    return x if x else '<MISSING>'
def desc(m):
    ether=0 if m.HasSubstructMatch(SMARTS_ESTER) or m.HasSubstructMatch(SMARTS_ANH) else len(m.GetSubstructMatches(SMARTS_ETHER))
    return {'MolWt':Descriptors.MolWt(m),'MolLogP':Descriptors.MolLogP(m),'TPSA':Descriptors.TPSA(m),
      'NumHDonors':Descriptors.NumHDonors(m),'NumHAcceptors':Descriptors.NumHAcceptors(m),
      'NumRotatableBonds':Descriptors.NumRotatableBonds(m),'RingCount':Descriptors.RingCount(m),
      'FractionCSP3':Descriptors.FractionCSP3(m),'nO':sum(a.GetSymbol()=='O' for a in m.GetAtoms()),
      'nN':sum(a.GetSymbol()=='N' for a in m.GetAtoms()),'nS':sum(a.GetSymbol()=='S' for a in m.GetAtoms()),
      'nP':sum(a.GetSymbol()=='P' for a in m.GetAtoms()),'nC':sum(a.GetSymbol()=='C' for a in m.GetAtoms()),
      'fr_amide':len(m.GetSubstructMatches(SMARTS_AMIDE)),'n_ether':ether}
NAMES=['MolWt','MolLogP','TPSA','NumHDonors','NumHAcceptors','NumRotatableBonds','RingCount','FractionCSP3','nO','nN','nS','nP','nC','fr_amide','n_ether']

def read_rows():
    wb=openpyxl.load_workbook(XLSX,read_only=True); ws=wb['修正后数据']; it=ws.iter_rows(values_only=True); h=list(next(it)); ix={n:i for i,n in enumerate(h)}
    cache={}; out=[]; sentinel=0
    for r in it:
        if r[ix['exp_id']] is None: continue
        metal=s(r[ix['Metal_Name']])
        if metal not in LANTH: continue
        try: d=float(s(r[ix['obsDvaluesValue']]))
        except: continue
        if d<=0: continue
        if d<1e-12: sentinel+=1; continue
        smi=s(r[ix['配体SMILES_修正后']])
        if not smi: continue
        if smi not in cache:
            m=Chem.MolFromSmiles(smi)
            cache[smi]=(None,None) if m is None else (desc(m),Chem.MolToSmiles(m,canonical=True))
        feats,structure_id=cache[smi]
        if feats is None: continue
        doi=norm(r[ix['DOI_修正后']])
        out.append({'doi':doi,'metal':metal,'acid':norm(r[ix['Acid_Concentration_M']]),'acid_name':norm(r[ix['Acid_Name']]),
          'solvent':norm(r[ix['Solvent_Name']]),'f_solvent':norm(r[ix['f_Solvent_Name']]),
          'temp':norm(r[ix['obsTempsValue']])+':'+norm(r[ix['obsTempUnit']]),
          'ligconc':norm(r[ix['Extractant_Concentration_M']]),'metalconc':norm(r[ix['Metal_Concentration_mM']]),
          'o_a':norm(r[ix['volType']])+':'+norm(r[ix['volValue']]),'third':norm(r[ix['thirdType']])+':'+norm(r[ix['thirdValue']]),
          'modifier':norm(r[ix['Phase_Modifier_Name']])+':'+norm(r[ix['Phase_Modifier_Concentration_M']]),
          'ligand':norm(r[ix['Extractant_Name']]),'structure_id':structure_id,'logD':math.log10(d),'cordis':'cordis' in doi.lower(),**feats})
    wb.close(); return out,sentinel

def make_groups(rows, keys, min_ligs=2, unit='ligand', require_controls=False):
    gr=collections.defaultdict(lambda:collections.defaultdict(list))
    unitkey='structure_id' if unit=='structure' else 'ligand'
    for x in rows:
        if require_controls and any(x[k]=='<MISSING>' or '<MISSING>' in x[k] for k in ['acid_name','acid','solvent','f_solvent','temp','ligconc']): continue
        gr[tuple(x[k] for k in keys)][x[unitkey]].append(x)
    out=[]
    for key,ligs in gr.items():
        recs=[]
        for lig,rr in ligs.items():
            # replicate rows collapse to median; experimental repeat count remains metadata, not independent n
            rec={n:statistics.median(z[n] for z in rr) for n in NAMES}
            rec.update(logD=statistics.median(z['logD'] for z in rr),ligand=lig,n_rows=len(rr),doi=rr[0]['doi'])
            recs.append(rec)
        if len(recs)>=min_ligs and len({round(r['MolWt'],4) for r in recs})>=2: out.append((key,recs))
    return out

def fit(groups, cluster=True):
    X=[]; y=[]; cl=[]; group_ids=[]
    for gi,(key,recs) in enumerate(groups):
        xm={n:statistics.mean(r[n] for r in recs) for n in NAMES}; ym=statistics.mean(r['logD'] for r in recs)
        for r in recs:
            X.append([r[n]-xm[n] for n in NAMES]); y.append(r['logD']-ym); cl.append(r['doi']); group_ids.append(gi)
    X=np.asarray(X,float); y=np.asarray(y,float); cl=np.asarray(cl); group_ids=np.asarray(group_ids)
    keep=[i for i in range(X.shape[1]) if X[:,i].std()>1e-12]; names=[NAMES[i] for i in keep]; X=X[:,keep]
    beta=np.linalg.lstsq(X,y,rcond=None)[0]; resid=y-X@beta; n,p=X.shape; G=len(set(cl)); dof=max(G-1,1)
    bread=np.linalg.pinv(X.T@X); meat=np.zeros((p,p))
    for c in set(cl):
        m=(cl==c); score=X[m].T@resid[m]; meat+=np.outer(score,score)
    # CR1 finite-cluster correction
    corr=(G/(G-1))*((n-1)/max(n-p,1)) if G>1 else 1
    cov=corr*bread@meat@bread
    se=np.sqrt(np.maximum(np.diag(cov),0)); t=beta/np.where(se>0,se,np.nan)
    try:
        from scipy.stats import t as tdist
        pvals=2*tdist.sf(np.abs(t),dof)
    except Exception:
        from math import erf,sqrt
        pvals=np.array([2*(1-0.5*(1+erf(abs(v)/sqrt(2)))) for v in t])
    # Holm adjusted p-values
    order=np.argsort(pvals); adj=np.ones(p); running=0
    for rank,i in enumerate(order):
        val=min(1.0,(p-rank)*pvals[i]); running=max(running,val); adj[i]=running
    # within centered R2; LODO DOI predictions vs same group mean baseline, balanced by DOI
    r2=1-float(resid@resid)/float(y@y) if float(y@y)>0 else float('nan')
    fold=[]
    for c in sorted(set(cl)):
        train=cl!=c; test=~train
        if train.sum()<=p+2 or not test.any(): continue
        b=np.linalg.lstsq(X[train],y[train],rcond=None)[0]
        # report DOI-level MAE, and baseline y=0 for each already-centered comparison group
        model=float(np.mean(np.abs(y[test]-X[test]@b)))
        base=float(np.mean(np.abs(y[test])))
        fold.append((c,model,base,int(test.sum())))
    return {'n':n,'groups':len(groups),'G':G,'p':p,'names':names,'beta':beta,'se':se,'t':t,'pval':pvals,'holm':adj,'r2':r2,'folds':fold}

def dump(label,res):
    print(f'\n=== {label} ===')
    print(f"DOI clusters={res['G']} groups={res['groups']} ligand-level n={res['n']} p={res['p']} R2={res['r2']:.3f}")
    print(f"{'term':22s} {'beta':>9s} {'CR1_SE':>9s} {'t':>7s} {'p':>9s} {'Holm':>9s}")
    for i,n in enumerate(res['names']): print(f"{n:22s} {res['beta'][i]:+9.4f} {res['se'][i]:9.4f} {res['t'][i]:7.2f} {res['pval'][i]:9.4g} {res['holm'][i]:9.4g}")
    if res['folds']:
        mod=[f[1] for f in res['folds']]; base=[f[2] for f in res['folds']]
        print(f"LODO DOI-fold median/mean MAE model={statistics.median(mod):.3f}/{statistics.mean(mod):.3f}, baseline={statistics.median(base):.3f}/{statistics.mean(base):.3f}; model wins {sum(a<b for a,b in zip(mod,base))}/{len(mod)} DOI folds")

def main():
    rows,sentinel=read_rows(); print(f'Rows={len(rows)} sentinel<1e-12 removed={sentinel}; DOI={len(set(x["doi"] for x in rows))}')
    specs=[('original DOI×metal×acid',['doi','metal','acid']),
      ('strict DOI×metal×acid-name×acid-conc×solvent×f-solvent×temp×ligand-conc', ['doi','metal','acid_name','acid','solvent','f_solvent','temp','ligconc']),
      ('strict+metal-loading+O/A+third-phase+modifier', ['doi','metal','acid_name','acid','solvent','f_solvent','temp','ligconc','metalconc','o_a','third','modifier'])]
    results=[]
    for label,keys in specs:
        g=make_groups(rows,keys)
        res=fit(g); dump(label,res); results.append((label,res))
    # stricter complete-case groups and canonical structure as ligand unit
    strict_keys=['doi','metal','acid_name','acid','solvent','f_solvent','temp','ligconc']
    g=make_groups(rows,strict_keys,unit='structure',require_controls=True)
    res=fit(g); dump('strict complete-case; canonical SMILES unit',res); results.append(('strict complete-case; structure unit',res))
    # CORDIS sensitivity under strict conditions, structure unit
    noncord=[r for r in rows if not r['cordis']]
    g=make_groups(noncord,strict_keys,unit='structure',require_controls=True)
    res=fit(g); dump('strict complete-case; structure unit; exclude CORDIS',res); results.append(('strict complete-case; structure unit; exclude CORDIS',res))
    # CORDIS sensitivity, under original grouping
    g=make_groups(noncord,['doi','metal','acid']); res=fit(g); dump('exclude CORDIS',res); results.append(('exclude CORDIS',res))
    os.makedirs(os.path.dirname(OUT),exist_ok=True)
    with io.open(OUT,'w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f); w.writerow(['model','term','beta','CR1_SE','t','p_cluster','p_Holm','n_ligand_level','groups','DOI_clusters','within_R2','LODO_median_MAE','LODO_mean_MAE','LODO_wins'])
        for label,r in results:
            folds=r['folds']; mods=[x[1] for x in folds]; bases=[x[2] for x in folds]
            for i,nm in enumerate(r['names']):
                w.writerow([label,nm,r['beta'][i],r['se'][i],r['t'][i],r['pval'][i],r['holm'][i],r['n'],r['groups'],r['G'],r['r2'],statistics.median(mods) if mods else '',statistics.mean(mods) if mods else '',sum(a<b for a,b in zip(mods,bases)) if mods else ''])
    print(f'\nSaved {OUT}')
if __name__=='__main__': main()
