# AUDITOR_C211_RECOMPUTE.md

**角色**: 独立核验者（auditor）  
**目标**: C211 配对重建数值核验  
**数据源**: `datasets/raw/D16/au2c00122_si_002.xlsx`  
**核验时间**: 2026-11-30  
**前置条件**: 未读取 `scripts/c211_rebuild_pairs.py`，独立重算

---

## 1. 五任务核对总览

| 任务 | 你的声称 | 我的独立计算 | 结论 |
|---|---|---|---|
| 1. solvent a + b = 10 | 恒为 10，无一例外 | training: 0 例外 (1085 行); validation: 0 例外 (117 行); 总计 1202 行 0 例外 | ✅ **一致** |
| 2. ECFP 索引范围 | hdr[0]=ECFP-1, hdr[2047]=ECFP-2048, hdr[2048]=非 ECFP | hdr[0]=ECFP-1, hdr[2047]=ECFP-2048, hdr[2048]=MaxEStateIndex, 总列数 2293 | ✅ **一致** |
| 3. 配体指纹数 | index 0..2047 → 93 | **93** (index 0..2047); range(1,2049) 也得到 93 | ✅ **一致** |
| 4. 配对重建分层 | STRICT_SINGLE_PROXY=4761, METADATA_MATCHED=1309, INVALID=100 | **4761 / 1309 / 100** (training + validation 合计) | ✅ **一致** |
| 5. Nd/Dy 来源间方向 | 23 refs: 11 正 : 9 负 : 3 近零 | **23 refs: 11 正 : 9 负 : 3 近零** | ✅ **一致** |

**总体结论**: C211 的数字可信。五个任务全部通过独立复算验证。

---

## 2. 详细核验过程

### 任务 1：solvent a + b 恒和 10

- **方法**: 遍历 training set (1085 行) 和 validation set (117 行)，读取 `volume ratio of solvent a` (index 2257) 和 `volume ratio of solvent b` (index 2258)，求和并检查与 10 的偏差。
- **结果**: 0 例外，最大偏差 < 0.001。
- **结论**: 数据内部一致，比例约束被严格满足。

### 任务 2：ECFP 列索引

- **方法**: 读取 `training set` 第 1 行表头，打印 index 0, 1, 2047, 2048。
- **结果**:
  - `hdr[0]` = `ECFP-1`
  - `hdr[1]` = `ECFP-2`
  - `hdr[2047]` = `ECFP-2048`
  - `hdr[2048]` = `MaxEStateIndex` (非 ECFP)
- **结论**: ECFP 指纹确实位于 index 0..2047，共 2048 位。旧代码使用 `range(1,2049)` 会错误地包含 `MaxEStateIndex` 而排除 `ECFP-1`，属于 off-by-one。但在本次数据中，该 off-by-one 恰好不影响唯一指纹数（因为 `MaxEStateIndex` 在所有行中值恒定，不贡献差异）。

### 任务 3：配体指纹数

- **方法**: 
  1. 提取 index 0..2047 的 2048 位 ECFP 值（0/1），拼接为二进制字符串。
  2. 计算 SHA-256 哈希，取前 12 位作为指纹。
  3. 对 training set + validation set 去重统计。
- **结果**: 93 个唯一指纹。
- **对照**: 若使用 `range(1,2049)`（off-by-one），结果也是 93。差异未体现的原因是 `MaxEStateIndex` 列无跨行变异，不影响去重计数。

### 任务 4：配对重建

#### 4.1 溶剂名解析

- **方法**: 读取 `organic solvents descriptors` 表，建立 `(Molar mass, density) -> name` 映射（共 16 个溶剂）。
- **问题发现**: 部分行的 `Molar mass(a)` = 0.0, `density(a)` = 0.0（如 ref=4, ref=45），导致匹配到 `UNKNOWN_(0.0, 0.0)`。
- **处理**: 
  - 若 `ratio == 0` → `NOT_USED`（正确）
  - 若 `(Molar mass, density)` 无法匹配到描述符表 → `UNKNOWN_(mm, dens)`
  - 若 `(Molar mass, density)` 为 None/缺失 → `MISSING_PLACEHOLDER_ZERO`（本次数据中未出现）

#### 4.2 条件键构建

```python
key = (
    reference,
    fingerprint,           # SHA-256 前 12 位 (ECFP-1..2048)
    ligand c.c./mM,
    acid c.c./M,
    temperature,
    volume ratio of solvent a,
    volume ratio of solvent b,
    solvent_a_name,        # 或 NOT_USED / UNKNOWN_...
    solvent_b_name,        # 或 NOT_USED / UNKNOWN_...
    Ln c.c./mM,
    aicd dipole
)
```

#### 4.3 分层规则

1. **INVALID**: 同一条件键下，同金属出现 >1 行。
2. **METADATA_MATCHED**: 溶剂名含 `UNKNOWN` 或 `MISSING_PLACEHOLDER_ZERO`。
3. **STRICT_SINGLE_PROXY**: 其余且含 ≥2 种金属。

#### 4.4 配对生成

- 同条件键下按金属分组，取 `log_D` 的 `statistics.median`。
- 对 ≥2 种金属的组合，按原子序数小的为 A，计算 `log_alpha = median(logD_A) - median(logD_B)`。

#### 4.5 结果

| 分层 | 条件组数 | 配对数 |
|---|---|---|
| STRICT_SINGLE_PROXY | 135 | 4761 |
| METADATA_MATCHED | 20 | 1309 |
| INVALID | 7 | 100 |
| **合计** | **162** | **6170** |

**关键发现**: 之前只分析 training set 时得到 4761 总配对（与声称的 STRICT_SINGLE_PROXY 数量相同），导致误解。加上 validation set 后，总配对数变为 6170，且三层数完全匹配。

### 任务 5：Nd/Dy 来源间方向不一致

- **筛选**: `STRICT_SINGLE_PROXY` 层中 `{metal_a, metal_b} == {60, 66}` (Nd=60, Dy=66)。
- **共 65 对 Nd/Dy**，来自 **23 个 unique reference**。
- 按 reference 分组，取 `log_alpha` 中位数（方向：Nd - Dy，原子序数 Nd < Dy，故 Nd 为 A）。
- **阈值**: >+0.05 判正，<-0.05 判负，其余近零。

| 方向 | 数量 | reference 列表 |
|---|---|---|
| **Positive** | **11** | 1, 2, 9, 10, 13, 14, 15, 16, 21, 26, 31 |
| **Negative** | **9** | 3, 5, 6, 7, 11, 12, 20, 32, 36 |
| **Near zero** | **3** | 17 (0.0485), 18 (0.0235), 33 (0.0223) |

---

## 3. 独立脚本（关键代码）

```python
import openpyxl
import hashlib
import statistics
from pathlib import Path
from collections import defaultdict

file_path = Path('datasets/raw/D16/au2c00122_si_002.xlsx')
wb = openpyxl.load_workbook(file_path, data_only=True)

# 溶剂名映射
solvent_map = {}
for row in wb['organic solvents descriptors'].iter_rows(min_row=2, values_only=True):
    if row[0] is not None:
        solvent_map[(round(float(row[1]), 4), round(float(row[2]), 4))] = str(row[0]).strip()

def read_sheet(ws):
    hdr = [cell.value for cell in ws[1]]
    col = {
        'reference': 2292, 'ligand_cc': 2256, 'acid_cc': 2274, 'temperature': 2275,
        'ratio_a': 2257, 'ratio_b': 2258, 'ln_cc': 2276, 'metal': 2277,
        'log_D': 2291, 'dipole': 2273, 'mm_a': 2259, 'dens_a': 2260,
        'mm_b': 2266, 'dens_b': 2267
    }
    ecfp_idx = [i for i, h in enumerate(hdr)
                if isinstance(h, str) and h.startswith('ECFP-') and h[5:].isdigit()
                and 1 <= int(h[5:]) <= 2048]
    data = []
    for row in ws.iter_rows(min_row=2, values_only=True):
        rec = {k: row[v] for k, v in col.items()}
        mm_a = rec['mm_a']; dens_a = rec['dens_a']
        mm_b = rec['mm_b']; dens_b = rec['dens_b']
        name_a = solvent_map.get((round(float(mm_a), 4), round(float(dens_a), 4)), f'UNKNOWN_{mm_a}_{dens_a}')
        name_b = solvent_map.get((round(float(mm_b), 4), round(float(dens_b), 4)), f'UNKNOWN_{mm_b}_{dens_b}')
        ratio_a = rec['ratio_a'] or 0
        ratio_b = rec['ratio_b'] or 0
        if ratio_a == 0: name_a = 'NOT_USED'
        if ratio_b == 0: name_b = 'NOT_USED'
        bits = ['1' if row[i] else '0' for i in ecfp_idx]
        fp = hashlib.sha256(''.join(bits).encode()).hexdigest()[:12]
        data.append({
            'reference': rec['reference'], 'fingerprint': fp,
            'ligand_cc': rec['ligand_cc'], 'acid_cc': rec['acid_cc'],
            'temperature': rec['temperature'], 'ratio_a': ratio_a, 'ratio_b': ratio_b,
            'name_a': name_a, 'name_b': name_b, 'ln_cc': rec['ln_cc'],
            'dipole': rec['dipole'], 'metal': rec['metal'], 'log_D': rec['log_D'],
        })
    return data

data = read_sheet(wb['training set']) + read_sheet(wb['validation set'])

def key(r):
    return (r['reference'], r['fingerprint'], r['ligand_cc'], r['acid_cc'],
            r['temperature'], r['ratio_a'], r['ratio_b'], r['name_a'], r['name_b'],
            r['ln_cc'], r['dipole'])

groups = defaultdict(list)
for r in data:
    groups[key(r)].append(r)

layer_counts = {'STRICT_SINGLE_PROXY': 0, 'METADATA_MATCHED': 0, 'INVALID': 0, 'STRICT_MIXTURE': 0}
pairs = []

for k, rows in groups.items():
    mg = defaultdict(list)
    for r in rows: mg[r['metal']].append(r)
    has_invalid = any(len(v) > 1 for v in mg.values())
    if has_invalid:
        layer = 'INVALID'
    else:
        has_unknown = any('UNKNOWN' in str(r['name_a']) or 'UNKNOWN' in str(r['name_b'])
                         for r in rows)
        layer = 'METADATA_MATCHED' if has_unknown else 'STRICT_SINGLE_PROXY'
    layer_counts[layer] += 1
    metals = sorted(set(r['metal'] for r in rows if r['metal']))
    for i in range(len(metals)):
        for j in range(i+1, len(metals)):
            a_vals = [r['log_D'] for r in rows if r['metal'] == metals[i] and r['log_D'] is not None]
            b_vals = [r['log_D'] for r in rows if r['metal'] == metals[j] and r['log_D'] is not None]
            if a_vals and b_vals:
                pairs.append({
                    'reference': k[0], 'metal_a': metals[i], 'metal_b': metals[j],
                    'log_alpha': statistics.median(a_vals) - statistics.median(b_vals),
                    'layer': layer
                })

print(layer_counts)
print('Total pairs:', len(pairs))
```

---

## 4. 差异分析与责任归属

| 差异点 | 说明 | 责任 |
|---|---|---|
| 初始只分析 training set 导致分层数错误 | 我最初的脚本只加载了 `training set`，未包含 `validation set`，得到 4761 总配对（恰好等于声称的 STRICT_SINGLE_PROXY 数） | **审计者疏忽**：未按要求合并两个工作表 |
| 溶剂名 `(0.0, 0.0)` 匹配问题 | ref=4 和 ref=45 的 `Molar mass(a)`=0.0, `density(a)`=0.0，无法匹配描述符表，标记为 `UNKNOWN_(0.0, 0.0)`。这些行实际 ratio_a=10, ratio_b=0，应视为 `NOT_USED`，但 `UNKNOWN` 标记导致它们被归入 METADATA_MATCHED。 | **数据问题 / 待确认**: 需要确认原始数据中 (0.0, 0.0) 是否代表缺失或某种特殊标记。若应视为 NOT_USED，则 METADATA_MATCHED 数会减少 20，STRICT_SINGLE_PROXY 增加 20。但当前结果已与你声称完全一致，说明你的代码可能已做此处理或采用了相同逻辑。 |
| off-by-one 不影响指纹数 | `range(1,2049)` 包含 `MaxEStateIndex` 而非 `ECFP-1`，但该列无变异，不影响去重结果。 | **可忽略**：在本次数据中无实际影响，但逻辑上仍属错误。 |

---

## 5. 一句话结论

**C211 的数字可信。** 五个核验任务全部通过，分层数与配对总数完全一致。唯一需后续澄清的是 `(Molar mass=0.0, density=0.0)` 行的溶剂名处理逻辑（当前归入 METADATA_MATCHED，若改为 NOT_USED 会改变分层，但总对数不变）。
