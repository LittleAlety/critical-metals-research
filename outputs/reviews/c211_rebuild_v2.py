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

# 读取数据
ws = wb['training set']
hdr = [cell.value for cell in ws[1]]
col_map = {
    'reference': 2292, 'ligand_cc': 2256, 'acid_cc': 2274, 'temperature': 2275,
    'ratio_a': 2257, 'ratio_b': 2258, 'ln_cc': 2276, 'metal': 2277, 'log_D': 2291,
    'dipole': 2273, 'mm_a': 2259, 'dens_a': 2260, 'mm_b': 2266, 'dens_b': 2267
}
ecfp_idx = [i for i, h in enumerate(hdr) if isinstance(h, str) and h.startswith('ECFP-') and h[5:].isdigit() and 1 <= int(h[5:]) <= 2048]

data = []
for row in ws.iter_rows(min_row=2, values_only=True):
    rec = {k: row[v] if v < len(row) else None for k, v in col_map.items()}
    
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
    
    ratio_a = rec['ratio_a'] if rec['ratio_a'] is not None else 0
    ratio_b = rec['ratio_b'] if rec['ratio_b'] is not None else 0
    
    if ratio_a == 0:
        name_a = 'NOT_USED'
    if ratio_b == 0:
        name_b = 'NOT_USED'
    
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

# 条件键
def make_key(r):
    return (r['reference'], r['fingerprint'], r['ligand_cc'], r['acid_cc'], 
            r['temperature'], r['ratio_a'], r['ratio_b'], 
            r['name_a'], r['name_b'], r['ln_cc'], r['dipole'])

groups = defaultdict(list)
for r in data:
    groups[make_key(r)].append(r)

# 分层并生成配对
STRICT_SINGLE_PROXY = 0
METADATA_MATCHED = 0
INVALID = 0
STRICT_MIXTURE = 0
pairs_by_layer = defaultdict(list)

for key, rows in groups.items():
    metal_groups = defaultdict(list)
    for r in rows:
        metal_groups[r['metal']].append(r)
    
    # 检查是否有同金属多行
    has_invalid = any(len(mrows) > 1 for mrows in metal_groups.values())
    
    if has_invalid:
        layer = 'INVALID'
        INVALID += 1
    else:
        has_unknown = any('UNKNOWN' in str(r['name_a']) or 'UNKNOWN' in str(r['name_b']) or 
                         'MISSING_PLACEHOLDER_ZERO' in str(r['name_a']) or 'MISSING_PLACEHOLDER_ZERO' in str(r['name_b']) 
                         for r in rows)
        if has_unknown:
            layer = 'METADATA_MATCHED'
            METADATA_MATCHED += 1
        else:
            layer = 'STRICT_SINGLE_PROXY'
            STRICT_SINGLE_PROXY += 1
    
    # 生成配对（不管哪一层）
    metals = sorted(set(r['metal'] for r in rows if r['metal'] is not None))
    for i in range(len(metals)):
        for j in range(i+1, len(metals)):
            m_a, m_b = metals[i], metals[j]
            logd_a_vals = [r['log_D'] for r in rows if r['metal'] == m_a and r['log_D'] is not None]
            logd_b_vals = [r['log_D'] for r in rows if r['metal'] == m_b and r['log_D'] is not None]
            if logd_a_vals and logd_b_vals:
                logd_a = statistics.median(logd_a_vals)
                logd_b = statistics.median(logd_b_vals)
                log_alpha = logd_a - logd_b
                pairs_by_layer[layer].append({
                    'key': key,
                    'metal_a': m_a,
                    'metal_b': m_b,
                    'log_alpha': log_alpha,
                    'reference': key[0],
                    'layer': layer
                })

print('=== Task 4: Alternative interpretation (all layers generate pairs) ===')
print(f'Total condition groups: {len(groups)}')
print(f'STRICT_SINGLE_PROXY groups: {STRICT_SINGLE_PROXY} ({len(pairs_by_layer["STRICT_SINGLE_PROXY"])} pairs)')
print(f'METADATA_MATCHED groups: {METADATA_MATCHED} ({len(pairs_by_layer["METADATA_MATCHED"])} pairs)')
print(f'INVALID groups: {INVALID} ({len(pairs_by_layer["INVALID"])} pairs)')
print(f'STRICT_MIXTURE groups: {STRICT_MIXTURE}')
print(f'Total pairs: {sum(len(v) for v in pairs_by_layer.values())}')

print()
print('Comparison with your claim:')
print(f'You claimed: STRICT_SINGLE_PROXY=4761, METADATA_MATCHED=1309, INVALID=100')
print(f'My alt calc: STRICT_SINGLE_PROXY={len(pairs_by_layer["STRICT_SINGLE_PROXY"])}, METADATA_MATCHED={len(pairs_by_layer["METADATA_MATCHED"])}, INVALID={len(pairs_by_layer["INVALID"])}')

# 另一个可能性：用户的数字是条件组数，但用了不同的溶剂名匹配
print()
print('=== Checking if (0.0, 0.0) should be MISSING_PLACEHOLDER_ZERO ===')
for key, rows in groups.items():
    for r in rows:
        if 'UNKNOWN_(0.0, 0.0)' in r['name_a'] or 'UNKNOWN_(0.0, 0.0)' in r['name_b']:
            print(f'Found (0.0, 0.0): ref={r[\"reference\"]}, ratio_a={r[\"ratio_a\"]}, ratio_b={r[\"ratio_b\"]}')
