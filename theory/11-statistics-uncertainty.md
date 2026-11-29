# T11 · 实验统计、误差传播与可靠性验证

版本 v0.2 | 状态：理论整理与教学推导；示例均为假设值，不是实验数据。

## T11.01 误差传播

若 $y=f(\mathbf x)$，小误差近似 $\mathrm{Var}(y)\approx\nabla f^T\Sigma\nabla f$。特别是 $D=C_o/C_a$：

$$\mathrm{Var}(\log_{10}D)\approx\frac1{(\ln10)^2}\left[\frac{\sigma_o^2}{C_o^2}+\frac{\sigma_a^2}{C_a^2}-2\frac{\mathrm{Cov}(C_o,C_a)}{C_o C_a}\right].$$

若 C_o 由守恒反算，则与 C_a 相关，不能默认独立。极低浓度、强非线性或删失时一阶近似不可靠，采用符合测量模型的区间或蒙特卡洛传播。

## T11.02 配对选择性不确定度

令 $x_A=\log D_A,x_B=\log D_B$，$s=x_A-x_B$：

$$\sigma_s^2=\sigma_A^2+\sigma_B^2-2\mathrm{Cov}(x_A,x_B).$$

共同实验误差可能部分抵消，也可能增加。示例 σ_A=σ_B=0.2，相关系数0.5 时 σ_s=0.2；独立时约0.283。对应自由能误差在简化交换模型下为 $RT\ln10\,\sigma_s$。配对必须在同条件下形成。没有独立误差估计时只报告敏感性分析，不能用差分自身构造必然成立的阈值。

## T11.03 重复、置信区间与来源依赖

独立同分布重复的样本均值 $\bar x=n^{-1}\sum x_i$，$s^2=\sum(x_i-\bar x)^2/(n-1)$，$SE=s/\sqrt n$；正态近似或正态独立条件下的 t 区间 $\bar x\pm t_{1-\alpha/2,n-1}SE$。实验重复、技术重复、文献记录、分子数、来源数不是同一 n。按独立原始实验/来源组进行 bootstrap 或 leave-one-source-out；少量组时区间不稳定，应报告局限。不要将模型随机种子当实验独立性。

## T11.04 删失与检测限

若 $C_a<L_a$、$C_o$ 已测，则 $D>C_o/L_a$（忽略 C_o 误差时），是下界，不是精确值。若 $C_o<L_o$，则 D 有上界。对选择性区间 $x_A\in[l_A,u_A],x_B\in[l_B,u_B]$，$s\in[l_A-u_B,u_A-l_B]$。不可用检测限的一半无条件填补；采用区间回归/删失似然，或单列并做敏感性分析。

## T11.05 模型评价

$$MAE=\frac1n\sum|y_i-\hat y_i|,\quad RMSE=\sqrt{\frac1n\sum(y_i-\hat y_i)^2},\quad R^2=1-\frac{\sum(y_i-\hat y_i)^2}{\sum(y_i-\bar y)^2}.$$

测试集 R² 可为负；常量目标时分母为零。误差指标需注明标签单位与条件。按 ligand、scaffold、source、metal-pair 分组或组合分组；同配对两端不可拆开造成泄漏。超参数选择在训练内嵌套完成，预处理也只拟合训练数据。

## T11.06 排序与可靠性

Kendall τ_b：$\tau_b=(C-D)/\sqrt{(C+D+T_x)(C+D+T_y)}$，C/D 为一致/反向对数，T_x/T_y 为仅一侧并列的对数；两侧均并列不计。分母为0时未定义。Top-k overlap $=|S_k^{pred}\cap S_k^{true}|/k$；需提前指定 tie-breaking 和共同候选池。

选单一候选的 regret（越大越好指标）$r=\max_{i\in P}y_i-y_{\hat i}$；Top-k best-found regret $=\max_{P}y-\max_{S_k^{pred}}y$。真实标签只在测试池全部可用时可计算；不能把模型预测当真值。若目标为最小化则反向。不能用高 R² 推断低 regret。

## T11.07 预测区间与拒判

Split conformal：训练集拟合模型，独立校准集残差 $r_i=|y_i-\hat y_i|$，取第 $\lceil(n_{cal}+1)(1-\alpha)\rceil$ 小的残差 q（若超过 n_cal，形式上区间无界），预测区间 $[\hat y-q,\hat y+q]$。在交换性下提供边际覆盖，不保证每个金属、配体家族或分布外样本的条件覆盖。报告经验覆盖率 $n^{-1}\sum\mathbf1(y_i\in I_i)$ 与平均区间宽度；按独立组校准需专门方案。拒判同时报告 coverage 和 risk，不能只报告保留样本精度。

## Agent 练习

人工配对误差及删失测试；真实数据首先统计独立来源与同条件对数。建立 random split 与 ligand/source grouped split 对照；报告每组样本量、MAE、负 R²、失败及区间覆盖。

## 阅读依据与边界

R06、R07；TREF11、TREF12；参见[原有文献矩阵](../references/REFERENCES.md)及[新增理论参考](REFERENCES.md)。具体体系参数须核验原文。

相关知识：[原知识13](../knowledge/13-data-construction.md)、[原知识14](../knowledge/14-ml-screening.md)。

[返回理论目录](README.md)
