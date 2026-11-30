# C211 配对重建 — 独立验证

- 脚本: `scripts/c211_validate.py`
- **结果: 12/12 PASS**

| 编号 | 检查项 | 结果 | 细节 |
|---|---|---|---|
| V1 | 无自配对 | ✅ PASS | self=0 |
| V2 | 方向固定为轻/重（原子序数升序） | ✅ PASS | bad=0 |
| V3 | logα = logD_A − logD_B | ✅ PASS | bad=0, max_dev=1.00e-06 |
| V4 | phase_ratio_O_A 全为空（SI 无 O/A） | ✅ PASS | nonempty=0 |
| V5 | 每条 pair 保留两端 measurement_id | ✅ PASS | bad=0 |
| V6 | 抽查 800 对: 从原始 logD 复算 logα 一致 | ✅ PASS | bad=0, max_dev=5.00e-07 |
| V7 | 每个 condition 的配对数 = k(k−1)/2 | ✅ PASS | bad=0 |
| V8 | 三层非空且加总等于总数 | ✅ PASS | STRICT=4761, META=1309, INVALID=100, sum=6170, total=6170 |
| V9 | INVALID 层记录保留 n_rows 信息 | ✅ PASS | bad=0 |
| V10 | STRICT 层溶剂身份全部已知 | ✅ PASS | bad=0 |
| V11 | 新旧配对总数均已记录且不同 | ✅ PASS | old=5923, new=6170, delta=+247 |
| V12 | 全部标注 median_method=statistics.median | ✅ PASS | bad=0 |

## 验证设计

本验证**不复用** `c211_rebuild_pairs.py` 的任何中间变量, 全部从原始 xlsx 重算：
- V3/V6 用原始 `log_D` 列独立复算 logα（V6 抽查 800 对）
- V7 用组合数学恒等式 k(k−1)/2 校验配对数
- V10 用分层定义反向校验（STRICT 层不应含 UNKNOWN）

V4 是本阶段最重要的红线检查：**O/A 必须全为空**。
若有一条非空, 说明 C210 R-01 的修复没有落地。
