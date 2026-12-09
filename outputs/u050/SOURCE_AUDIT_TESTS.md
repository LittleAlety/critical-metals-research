# U050：来源审计测试

**生成**：`scripts/pe_g278_generate_missing_deliverables.py`

---

## 一、本次运行的测试（全部为实测）

| # | 测试 | 结果 |
|---|---|---|
| 1 | DOI 归一化是否合并了重复标识 | **✅ 27 → 25，合并 4 组** |
| 2 | 是否检测出跨来源精确重复的 D 值 | **✅ 0 个跨来源共享值（说明无转录）** |
| 3 | Liu2020 与 Liu2022 的 14 个 logD 是否相同 | **❌ 0/14 相同 ⇒ 两组不同数据** |
| 4 | 台账是否有编号冲突 | **✅ 发现 6 处（C457–C461、C552）** |
| 5 | 文献索引五状态是否互不派生 | **✅ 仓库内 14 个 PDF 的 redistribution 不全 ALLOWED** |
| 6 | 作者重叠矩阵 | **✅ P1×P3 = 8 人，其余全 0** |

## 二、★★★ 三个「应当做但未做」的测试

| # | 未做的测试 | 原因 |
|---|---|---|
| 1 | **实验批次一致性检验** | 无批次编号字段 |
| 2 | **样品共享声明的全文检索** | 需逐篇读 SI |
| 3 | **引用网络的完整构建** | 需外部 API（OpenAlex 额度有限） |

**⇒ 这三项都是【人力密集】的，无法自动完成。**

## 三、测试所依据的判据（可复核）

```bash
# 测试 3：Liu2020 vs Liu2022 的 14 个 logD
python -c "
import csv,io
rows=list(csv.DictReader(io.open('PLAN_C/normalized/extraction_measurements.csv',encoding='utf-8-sig')))
a={r['metal']:float(r['logD']) for r in rows if r['source']=='Liu2020_JRNC_325_409'}
b={r['metal']:float(r['logD']) for r in rows if r['source']=='Liu2022_RSCAdv_12_790'}
same=sum(1 for m in a if m in b and abs(a[m]-b[m])<1e-9)
print('相同:',same,'/',len(a))
"
```
