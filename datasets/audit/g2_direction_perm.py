#!/usr/bin/env python3
# G2-② 阶段 7（最后一道关）：方向准确率的置换检验
#
# 阶段 6 的 T1 用二项检验 vs 多数类基线，但 kNN 回归会向均值收缩，
# 当类不平衡时可能「假装」准确。这里用置换检验直接构造零分布：
# 打乱 配体↔结构 对应，看方向准确率能到多少。
#
# 依赖：numpy + stdlib
import os, collections, statistics
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
XLSX = os.path.join(HERE, "..", "raw", "D16", "au2c00122_si_002.xlsx")
PAIRS = [(59,60,"Pr/Nd"),(65,66,"Tb/Dy"),(60,66,"Nd/Dy"),(68,67,"Er/Ho"),
         (57,58,"La/Ce"),(60,65,"Nd/Tb"),(63,64,"Eu/Gd"),(64,65,"Gd/Tb")]

def load():
    import openpyxl
    wb = openpyxl.load_workbook(XLSX, read_only=True, data_only=True)
    rows=[]
    for sheet in ["training set","validation set"]:
        ws=wb[sheet]; it=ws.iter_rows(values_only=True); hdr=list(next(it))
        I={h:i for i,h in enumerate(hdr) if h}
        for r in it:
            if r[I["log_D"]] is None: continue
            rows.append(dict(fp=tuple(r[0:2048]),lig=r[I["ligand c.c./mM"]],
                acid=r[I["acid c.c./M"]],T=r[I["temperature"]],
                ra=r[I["volume ratio of solvent a"]],rb=r[I["volume ratio of solvent b"]],
                logD=float(r[I["log_D"]]),ref=r[I["reference"]],el=r[I["Atomic Number_metal "]]))
    return rows

def main():
    rows=load()
    fp2=collections.defaultdict(list)
    for r in rows: fp2[r["fp"]].append(r)
    ligs=list(fp2.keys()); n=len(ligs)
    X=np.array(ligs,dtype=np.float64)
    S=np.zeros((n,n)); sums=X.sum(axis=1); D=np.dot(X,X.T)
    for i in range(n):
        for j in range(i,n):
            u=sums[i]+sums[j]-D[i,j]
            S[i,j]=S[j,i]=D[i,j]/u if u>0 else 0.0

    def lig_delta(fp,a,b):
        pk=collections.defaultdict(lambda: collections.defaultdict(list))
        for r in fp2[fp]:
            k=(r["ref"],r["lig"],r["acid"],r["T"],r["ra"],r["rb"]); pk[k][r["el"]].append(r["logD"])
        ds=[statistics.mean(p[a])-statistics.mean(p[b]) for p in pk.values() if a in p and b in p]
        return statistics.mean(ds) if ds else None

    def acc(Ssub,y,k):
        m=len(y); h=t=0
        for pos in range(m):
            tr=np.delete(np.arange(m),pos); sims=Ssub[pos,tr]
            o=np.argsort(-sims)[:k]; w=sims[o]
            pred=float(np.dot(w,y[tr][o])/w.sum()) if w.sum()>0 else y[tr].mean()
            if abs(pred)>0.02 and abs(y[pos])>0.02:
                t+=1
                if np.sign(pred)==np.sign(y[pos]): h+=1
        return (h/t if t else 0.0)

    rng=np.random.default_rng(20261128)
    print("=== 方向准确率的置换检验（500 次，打乱结构↔标签）===")
    print(f"{'pair':8} {'k':>2} {'实测准确':>8} {'零均值':>8} {'π95':>8} {'p值':>7}  判定")
    passed=[]
    for a,b,name in PAIRS:
        vals={i:lig_delta(fp,a,b) for i,fp in enumerate(ligs)}
        vals={i:v for i,v in vals.items() if v is not None}
        if len(vals)<10: continue
        idxs=np.array(sorted(vals)); y=np.array([vals[i] for i in idxs])
        Ssub=S[np.ix_(idxs,idxs)]
        best=None
        for k in (1,3,5):
            a_=acc(Ssub,y,k)
            if best is None or a_>best[1]: best=(k,a_)
        k,acc_obs=best
        null=[]
        for _ in range(500):
            perm=rng.permutation(len(y))
            null.append(acc(Ssub[np.ix_(perm,perm)],y,k))
        null=np.array(null)
        from math import comb
        p=float((null>=acc_obs).mean())
        ok = p<0.05
        if ok: passed.append(name)
        print(f"{name:8} {k:2} {acc_obs:8.0%} {null.mean():8.0%} "
              f"{np.percentile(null,95):8.0%} {p:7.3f}  {'显著' if ok else '不显著'}")
    print(f"\n=== 最终：结构能预测选择性方向的对 ===")
    print(f"{passed if passed else '无'}")

if __name__=="__main__": main()
