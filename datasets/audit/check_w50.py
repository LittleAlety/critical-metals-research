#!/usr/bin/env python3
# REV-18 审计：提取 R06 的 "new ligands 1-4 as the test set" sheet 数据
import os, collections, statistics
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
XLSX = os.path.join(HERE, "..", "raw", "D16", "au2c00122_si_002.xlsx")
THRESH = 0.02

def main():
    wb = openpyxl.load_workbook(XLSX, read_only=True, data_only=True)
    print("Sheets:", wb.sheetnames)
    
    # 检查是否有 test set sheet
    target = "new ligands 1-4 as the test set"
    if target in wb.sheetnames:
        ws = wb[target]
        print(f"\n找到 sheet: {target}")
        print(f"行数: {ws.max_row}, 列数: {ws.max_column}")
        
        # 读表头
        it = ws.iter_rows(values_only=True)
        hdr = list(next(it))
        print(f"表头: {hdr[:10]}...")
        
        # 读数据
        rows = []
        for r in it:
            if any(v is not None for v in r):
                rows.append(r)
        print(f"数据行数: {len(rows)}")
        
        # 找关键列
        I = {h: i for i, h in enumerate(hdr) if h}
        print(f"关键列: {list(I.keys())[:10]}...")
        
        # 提取配体信息
        if "log_D" in I:
            for r in rows[:5]:
                print(f"  行: MW={r[I.get('MolWt', -1)]}, logD={r[I['log_D']]}, "
                      f"fr_amide={r[I.get('fr_amide', -1)]}, fr_ether={r[I.get('fr_ether', -1)]}")
    else:
        print(f"\n未找到 sheet: {target}")
        print("可用的 sheets:")
        for name in wb.sheetnames:
            print(f"  {name}")

if __name__ == "__main__":
    main()
