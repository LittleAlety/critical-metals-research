import openpyxl
import hashlib
import statistics
from pathlib import Path
from collections import defaultdict

file_path = Path('F:/偷偷做点东西/Critical-Metals-Research-v0.2/datasets/raw/D16/au2c00122_si_002.xlsx')
wb = openpyxl.load_workbook(file_path, data_only=True)

# 构建溶剂名映射
solvent_ws = wb['organic solvents descriptors']
solvent_map = {}
for row in solvent_ws.iter_rows(min_row=2, values_only=True):
    if row[0] is not None:
        name = str(row[0]).strip()
        mm = round(float(row[1]), 4) if row[1] is not None else None
        dens = round(float(row[2]), 4) if row[2] is not None else None
        if mm is not None and dens is not None:
            key = (mm, dens)
            solvent_map[key] = name

print(f'Loaded {len(solvent_map)} solvent mappings')
print('Sample:', list(solvent_map.items())[:3])

# 读取数据
def read_sheet(ws):
    hdr = [cell.value for cell in ws[1]]
    
    # 列索引 (注意列名可能有空格)
    col_map = {
        'reference': None,
        'ligand_cc': None,
        'acid_cc': None,
        'temperature': None,
        'ratio_a': None,
        'ratio_b': None,
        'ln_cc': None,
        'metal': None,
        'log_D': None,
        'dipole': None,
        'mm_a': 2259,
        'dens_a': 2260,
        'mm_b': 2266,
        'dens_b': 2267,
    }
    
    for i, h in enumerate(hdr):
        if h == 'reference':
            col_map['reference'] = i
        elif h == 'ligand c.c./mM':
            col_map['ligand_cc'] = i
        elif h == 'acid c.c./M':
            col_map['acid_cc'] = i
        elif h == 'temperature':
            col_map['temperature'] = i
        elif h == 'volume ratio of solvent a':
            col_map['ratio_a'] = i
        elif h == 'volume ratio of solvent b':
            col_map['ratio_b'] = i
        elif h == 'Ln c.c./mM':
            col_map['ln_cc'] = i
        elif h == 'Atomic Number_metal ':
            col_map['metal'] = i
        elif h == 'log_D':
            col_map['log_D'] = i
        elif h == 'aicd dipole':
            col_map['dipole'] = i
    
    print(f"Columns found: {col_map}")
    
    # ECFP columns (0..2047)
    ecfp_idx = [i for i, h in enumerate(hdr) if isinstance(h, str) and h.startswith('ECFP-') and h[5:].isdigit() and 1 <= int(h[5:]) <= 2048]
    
    data = []
    for row in ws.iter_rows(min_row=2, values_only=True):
        rec = {}
        for k, v in col_map.items():
            if v is not None:
                rec[k] = row[v] if v < len(row) else None
            else:
                rec[k] = None
        
        # 溶剂名
        mm_a = rec['mm_a']
        dens_a = rec['dens_a']
        mm_b = rec['mm_b']
        dens_b = rec['dens_b']
        
        if mm_a is not None and dens_a is not None:
            key_a = (round(float(mm_a), 4), round(float(dens_a), 4))
            name_a = solvent_map.get(key_a, f'UNKNOWN_{key_a}')
        else:
            name_a = 'MISSING_PLACEHOLDER_ZERO'
        
        if mm_b is not None and dens_b is not None:
            key_b = (round(float(mm_b), 4), round(float(dens_b), 4))
            name_b = solvent_map.get(key_b, f'UNKNOWN_{key_b}')
        else:
            name_b = 'MISSING_PLACEHOLDER_ZERO'
        
        # ratio == 0 的处理
        ratio_a = rec['ratio_a'] if rec['ratio_a'] is not None else 0
        ratio_b = rec['ratio_b'] if rec['ratio_b'] is not None else 0
        
        if ratio_a == 0:
            name_a = 'NOT_USED'
        if ratio_b == 0:
            name_b = 'NOT_USED'
        
        # fingerprint
        bits = ['1' if row[i] else '0' for i in ecfp_idx]
        fp = hashlib.sha256(''.join(bits).encode()).hexdigest()[:12]
        
        data.append({
            'reference': rec['reference'],
            'fingerprint': fp,
            'ligand_cc': rec['ligand_cc'],
            'acid_cc': rec['acid_cc'],
            'temperature': rec['temperature'],
            'ratio_a': ratio_a,
            'ratio_b': ratio_b,
            'name_a': name_a,
            'name_b': name_b,
            'ln_cc': rec['ln_cc'],
            'dipole': rec['dipole'],
            'metal': rec['metal'],
            'log_D': rec['log_D'],
        })
    return data

train = read_sheet(wb['training set'])
val = read_sheet(wb['validation set'])
all_data = train + val
print(f'Total rows: {len(all_data)}')

# 检查几个样本
print()
print('Sample rows:')
for r in all_data[:3]:
    print(f"  ref={r['reference']}, metal={r['metal']}, log_D={r['log_D']}, solvent_a={r['name_a']}, solvent_b={r['name_b']}")

# 条件键
def make_key(r):
    return (r['reference'], r['fingerprint'], r['ligand_cc'], r['acid_cc'], 
            r['temperature'], r['ratio_a'], r['ratio_b'], 
            r['name_a'], r['name_b'], r['ln_cc'], r['dipole'])

# 按条件键分组
groups = defaultdict(list)
for r in all_data:
    groups[make_key(r)].append(r)

print(f'Total condition groups: {len(groups)}')

# 分类统计
STRICT_SINGLE_PROXY = 0
METADATA_MATCHED = 0
INVALID = 0
STRICT_MIXTURE = 0
pairs = []

for key, rows in groups.items():
    # 同键同金属检查
    metal_groups = defaultdict(list)
    for r in rows:
        metal_groups[r['metal']].append(r)
    
    # 检查是否有同金属多行
    has_invalid = False
    for metal, mrows in metal_groups.items():
        if len(mrows) > 1:
            has_invalid = True
    
    if has_invalid:
        INVALID += 1
        continue
    
    # 检查溶剂名
    has_unknown = False
    for r in rows:
        if 'UNKNOWN' in str(r['name_a']) or 'UNKNOWN' in str(r['name_b']):
            has_unknown = True
            break
        if 'MISSING_PLACEHOLDER_ZERO' in str(r['name_a']) or 'MISSING_PLACEHOLDER_ZERO' in str(r['name_b']):
            has_unknown = True
            break
    
    if has_unknown:
        METADATA_MATCHED += 1
        continue
    
    # 检查是否有多种金属
    metals = sorted(set(r['metal'] for r in rows if r['metal'] is not None))
    if len(metals) >= 2:
        STRICT_SINGLE_PROXY += 1
        # 生成对数 - 按原子序数小的为 A
        for i in range(len(metals)):
            for j in range(i+1, len(metals)):
                m_a, m_b = metals[i], metals[j]  # 原子序数小的在前
                logd_a_vals = [r['log_D'] for r in rows if r['metal'] == m_a and r['log_D'] is not None]
                logd_b_vals = [r['log_D'] for r in rows if r['metal'] == m_b and r['log_D'] is not None]
                if logd_a_vals and logd_b_vals:
                    logd_a = statistics.median(logd_a_vals)
                    logd_b = statistics.median(logd_b_vals)
                    log_alpha = logd_a - logd_b
                    pairs.append({
                        'key': key,
                        'metal_a': m_a,
                        'metal_b': m_b,
                        'log_alpha': log_alpha,
                        'reference': key[0],
                        'layer': 'STRICT_SINGLE_PROXY'
                    })
    else:
        # 单金属，不算配对
        pass

print()
print('=== Task 4: Pair reconstruction results ===')
print(f'Total condition groups: {len(groups)}')
print(f'STRICT_SINGLE_PROXY groups: {STRICT_SINGLE_PROXY}')
print(f'METADATA_MATCHED groups: {METADATA_MATCHED}')
print(f'INVALID groups: {INVALID}')
print(f'STRICT_MIXTURE groups: {STRICT_MIXTURE}')
print(f'Total pairs generated: {len(pairs)}')
print()
print('Comparison with your claim:')
print(f'You claimed: STRICT_SINGLE_PROXY=4761, METADATA_MATCHED=1309, INVALID=100')
print(f'My calculation: STRICT_SINGLE_PROXY={STRICT_SINGLE_PROXY}, METADATA_MATCHED={METADATA_MATCHED}, INVALID={INVALID}')

# 保存结果供任务 5 使用
import json
with open('F:/偷偷做点东西/Critical-Metals-Research-v0.2/outputs/reviews/c211_pairs.json', 'w') as f:
    json.dump(pairs, f)
print()
print(f'Saved {len(pairs)} pairs to c211_pairs.json')
