# C219 补充核查：SMILES 列存在系统性错误

- 日期：2026-12-01
- 性质：**对「新数据集」字段质量的核查**（比重叠性更严重的问题）
- 数据：`F:\偷偷做点东西\关键金属数据资料等24项文件\all_data_<Metal>.csv`
- 脚本：本文件内联命令（见 §六）

---

## 一、问题

**`Extractant_SMILES` 列里，同一个 SMILES 被赋给了多个完全不同的配体名。**

### 1.1 最严重的一例

**`(PhSO3Na)2-BTBP`** 是双三嗪基吡啶（BTBP）类配体 —— 含 2 个 1,2,4-三嗪环、2 个吡啶环、芳香性。
**但它的 SMILES 是：**

```
CCCCCCCCN(CCCCCCCC)C(=O)COCC(=O)N(CCCCCCCC)CCCCCCCC
```

**这就是 TODGA**（N,N,N',N'-四辛基二甘醇酰胺，C36H72N2O3）。

| 配体名 | 应该是 | 数据集给的 SMILES |
|---|---|---|
| `(PhSO3Na)2-BTBP` | BTBP 类（三嗪+吡啶，芳香） | **TODGA（脂肪链二甘醇酰胺）** ❌ |
| `(PhSO3Na)2-BTPhen` | BTPhen 类（三嗪+菲咯啉，芳香） | **TODGA** ❌ |
| `CITAM` | 未知但显然非 TODGA | **TODGA** ❌ |
| `PHEN-6OH` | 菲咯啉衍生物 | **TODGA** ❌ |
| `PHEN-dialcohol` | 菲咯啉衍生物 | **TODGA** ❌ |

**同一个 TODGA SMILES 被赋给了 22 个不同的配体名。**

### 1.2 规模

| 项 | 数量 |
|---|---:|
| 不同 SMILES | 240 |
| 不同配体名 | 290 |
| **一个 SMILES 对应多个配体名** | **19 个 SMILES** |
| 一个配体名对应多个 SMILES | 6 个 |

**最大的一簇：TODGA 的 SMILES → 22 个不同配体名。**
（如 `(PhSO3Na)2-BTBP`、`(PhSO3Na)2-BTPhen`、`CITAM`、`PHEN-6OH`、`PHEN-dialcohol` …）

**另有一簇：`TODGA, TWE-19` / `TODGA, TWE-21` / … / `TODGA, TWE-27` 共 12 个名字共用同一 SMILES。**

---

## 二、这意味着什么

### 2.1 我的「218 个可解析 SMILES → 94 有醚 / 79 无醚」这个统计**不可信**

那个分类是**按 SMILES 去重**做的。但 SMILES 与配体名不是一对一：

- 若按 **SMILES** 去重 → 240 个不同结构，但**其中 19 个被多个名字共用**
- 若按 **配体名** 去重 → 290 个名字，但**其中一个名字可能有 2 个 SMILES**

**⇒ 无论按哪个去重，都可能把不同配体算成同一个，或把同一个算成不同个。**

### 2.2 先前「7 个来源同时含两组」的判定也要打折

那 7 个判定是基于 SMILES 分类的。**如果某些配体的 SMILES 是错的（如 BTBP 被标成 TODGA），
那「有醚/无醚」的标签本身就是错的。**

**最具体的风险**：
- `cordis/211267` 有 **108 个配体名**，但里面 33 个「有醚」里可能有一部分是 BTBP/BTPhen **被误标为 TODGA 的结构**
- **BTBP/BTPhen 根本不含醚氧**（它们是含氮芳香杂环）⇒ 若它们被标成 TODGA SMILES，就会被误判成「有醚」

### 2.3 这解释了为什么「cordis 只有 3 个金属」这个限制不影响我初步判断

即使忽略 SMILES 错误，cordis 也只有 **Am/Cm/Eu** 三个金属，对「稀土选择性」结论用处有限。

---

## 三、为什么会出现这种错误（推测，未验证）

| 可能原因 | 证据 |
|---|---|
| **配体名与 SMILES 是两列独立录入，未做一致性校验** | 同一个 SMILES 跨越完全不同的化学族（BTBP vs DGA） |
| 可能有默认填充 / 复制粘贴 | TODGA 是最常见的 DGA，成了「默认值」 |
| 原始数据库（Aurora Clark 组）可能有配体 ID 映射表，但本 CSV 导出时丢失 | `entry_author` 多为 `Aurora Clark` |

**⇒ 未验证，只是推测。**

---

## 四、这对整批数据的评估结论（修正）

| 项 | 修正后 |
|---|---|
| 行数 22,444 | ✅ 成立 |
| 有 SMILES 列 | ⚠️ **有，但至少 19 个 SMILES 与配体名不匹配，最大一簇 22 个名字共用 TODGA** |
| 有酸类型 | ✅ 成立（`Acid_Name` 100% 非空，9 种） |
| **可用于「醚氧对照」** | ❌ **不能直接用** —— 必须先修 SMILES 映射，否则「有醚/无醚」标签不可信 |
| 可用于探索性发现候选配体 | ⚠️ **需先按配体名人工核对结构**，不能直接信 SMILES |

---

## 五、这是本项目第 N 次「字段看起来很全，但内容是错的」

**与本项目此前的模式完全一致**：

| 此前 | 本次 |
|---|---|
| `pH_eq` 预填伪造值 | **SMILES 列把 TODGA 赋给 BTBP** |
| DATA_TEMPLATE 两行表头伪 CSV | 一个 SMILES 对 22 个名字 |
| 「装饰性断言」写了 assert 但不执行 | 「100% 非空」但内容是错的 |

**⇒ 「非空率 100%」不等于「内容正确」。这是我第 8 次踩同一个坑。**

---

## 六、复现命令

```bash
PY="C:/Users/Little Alety/.dsh/dsh-runtimes/dsh-primary-runtime/dependencies/python/python.exe"
"$PY" -c "
import csv,io,glob,collections
D=r'F:/偷偷做点东西/关键金属数据资料等24项文件'
s=lambda v: '' if v is None else str(v).strip()
rows=[]
for f in sorted(glob.glob(D+'/all_data_*.csv')):
    rows+=list(csv.DictReader(io.open(f,encoding='utf-8',errors='ignore')))
m=collections.defaultdict(set)
for r in rows:
    sm,n=s(r.get('Extractant_SMILES')),s(r.get('Extractant_Name'))
    if sm and n and sm!='-': m[sm].add(n)
for sm,v in sorted(m.items(),key=lambda x:-len(x[1]))[:3]:
    print(sm[:50], '→', len(v), '个名字')
"
```

---

## 七、一句话

> **「SMILES 100% 非空」是我先前夸这批数据的理由之一。**
> **但 `(PhSO3Na)2-BTBP` 的 SMILES 是 TODGA —— 一个含三嗪的芳香配体被标成了脂肪族二甘醇酰胺。**
> **同一 SMILES 覆盖 22 个不同配体名。**
>
> **⇒ 这批数据的 SMILES 列不能直接用于结构分类。我先前所有基于 SMILES 的「有醚/无醚」统计都要作废。**
