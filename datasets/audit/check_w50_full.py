#!/usr/bin/env python3
# REV-18 审计：完整提取 R06 test set 并验证 W50 声称
import os, collections, statistics
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
XLSX = os.path.join(HERE, "..", "raw", "D16", "au2c00122_si_002.xlsx")
THRESH = 0.02
PAIRS = [(60, 66, "Nd/Dy"), (57, 58, "La/Ce"), (59, 60, "Pr/Nd"),
         (64, 65, "Gd/Tb"), (62, 63, "Sm/Eu"), (63, 64, "Eu/Gd")]

def main():
    wb = openpyxl.load_workbook(XLSX, read_only=True, data_only=True)
    
    # 读 training + validation set
    train_fps = set()
    train_rows = []
    for sheet in ["training set", "validation set"]:
        ws = wb[sheet]
        it = ws.iter_rows(values_only=True)
        hdr = list(next(it))
        I = {h: i for i, h in enumerate(hdr) if h}
        for r in it:
            if r[I["log_D"]] is None:
                continue
            fp = tuple(r[0:2048])
            train_fps.add(fp)
            train_rows.append(dict(
                fp=fp,
                ref=r[I["reference"]],
                logD=float(r[I["log_D"]]),
                el=int(r[I["Atomic Number_metal "]]),
                mw=float(r[I["MolWt"]] or 0),
                fr_amide=float(r[I["fr_amide"]] or 0),
                fr_ether=float(r[I["fr_ether"]] or 0),
                fr_Ar_N=float(r[I["fr_Ar_N"]] or 0),
                NumHeteroatoms=float(r[I["NumHeteroatoms"]] or 0),
                NumHAcceptors=float(r[I["NumHAcceptors"]] or 0),
            ))
    
    print(f"训练集唯一指纹数: {len(train_fps)}")
    
    # 读 test set
    ws = wb["new ligands 1-4 as the test set"]
    it = ws.iter_rows(values_only=True)
    hdr = list(next(it))
    I = {h: i for i, h in enumerate(hdr) if h}
    
    test_rows = []
    for r in it:
        if r[I["log_D"]] is None:
            continue
        fp = tuple(r[0:2048])
        test_rows.append(dict(
            fp=fp,
            mw=float(r[I["MolWt"]] or 0),
            fr_amide=float(r[I["fr_amide"]] or 0),
            fr_ether=float(r[I["fr_ether"]] or 0),
            fr_Ar_N=float(r[I["fr_Ar_N"]] or 0),
            NumHeteroatoms=float(r[I["NumHeteroatoms"]] or 0),
            NumHAcceptors=float(r[I["NumHAcceptors"]] or 0),
            logD=float(r[I["log_D"]]),
            el=int(r[I["Atomic Number_metal "]]),
        ))
    
    # 去重配体
    test_fpd = {}
    for r in test_rows:
        test_fpd.setdefault(r["fp"], r)
    
    print(f"\nTest set 唯一配体数: {len(test_fpd)}")
    
    # 指纹重叠检查
    overlap = train_fps & set(test_fpd.keys())
    print(f"指纹重叠: {len(overlap)}")
    
    # 配体特征
    print("\n=== Test set 配体特征 ===")
    for fp, r in test_fpd.items():
        print(f"  MW={r['mw']:.1f}, fr_amide={r['fr_amide']:.0f}, fr_ether={r['fr_ether']:.0f}, "
              f"fr_Ar_N={r['fr_Ar_N']:.0f}, 杂原子={r['NumHeteroatoms']:.0f}, "
              f"H受体={r['NumHAcceptors']:.0f}")
    
    # 计算每对的方向
    print("\n=== Test set 每对金属的方向 ===")
    pk = collections.defaultdict(lambda: collections.defaultdict(list))
    for r in test_rows:
        k = r["fp"]
        pk[k][r["el"]].append(r["logD"])
    
    for fp, r in test_fpd.items():
        print(f"\n配体 (MW={r['mw']:.0f}):")
        for a, b, nm in PAIRS:
            if a in pk[fp] and b in pk[fp]:
                d = statistics.mean(pk[fp][a]) - statistics.mean(pk[fp][b])
                direction = "重稀土" if d < -THRESH else ("轻稀土" if d > THRESH else "近简并")
                print(f"  {nm}: Δ={d:+.3f} → {direction}")

if __name__ == "__main__":
    main()
