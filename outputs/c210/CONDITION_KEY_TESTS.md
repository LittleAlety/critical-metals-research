# C210 对抗性测试结果

- 脚本: `scripts/c210_key_tests.py`
- **结果: 10/10 PASS**

| 用例 | 结果 | 说明 |
|---|---|---|
| T1 金属初始浓度不同 -> 旧键错误合并, 新键正确区分 | ✅ PASS | 旧键 same=True(应为True=缺陷), 新键 same=False(应为False) |
| T2 内部溶剂组成比 7:3 vs 5:5 必须区分, 且恒和 10（非 O/A） | ✅ PASS | distinct=True, sums=10.0/10.0 |
| T3 溶剂身份不同（甲苯 vs 十二烷）但比例同 -> 无身份键错误合并, 有身份键区分 | ✅ PASS | identity=toluene vs n-dodecane, merged_without=True |
| T4 同键同金属但 aicd dipole 不同 -> 旧键合并(错), 新键拆开(对) | ✅ PASS | old_merge=True, new_split=True |
| T5 偶数样本 [1.0, 3.0] 中位数必须 2.0（旧算法给 3.0） | ✅ PASS | old=3.0, new=2.0 |
| T5b 偶数样本 [1,2,3,10] 中位数必须 2.5（旧算法给 3.0） | ✅ PASS | old=3.0, new=2.5 |
| T5c 奇数样本 [1,2,3] 两算法都应为 2.0 | ✅ PASS | old=2.0, new=2.0 |
| T6 酸类型未指定 -> 浓度相同也不得断言同条件 | ✅ PASS | acid_type=NOT_SPECIFIED_IN_SI, can_assert=False(应为False) |
| T7 仅 ECFP-1 不同 -> 正确哈希必须区分, 旧哈希(漏 index 0)会合并 | ✅ PASS | ok_differ=True, wrong_merge=True |
| T8 Molar mass=0 且 density=0 -> 必须记 missing, 不得当真实值 | ✅ PASS | is_missing=True |

## 设计原则

每个用例都构造一个**具体的、会出错的数据组合**，然后断言：
- 有缺陷的键/算法**确实**会犯错（证明缺陷是真的）
- 修正后的键/算法**确实**不犯错（证明修复有效）

T5/T7 尤其重要：它们分别对应 `sorted(v)[len(v)//2]` 的上中位数偏差，
和 `range(1,2049)` 的 ECFP off-by-one —— 这两个都是**代码级**缺陷，
靠读报告看不出来，必须靠测试钉死。
