# P00 公式审计

> **重要限制**：本审计**没有**能力判断数学推导是否正确。
> 下表只给「可核查的形式属性」，`derivation_ok` 一律为 `NOT_CHECKED`。

## 口径卡

```
1. 量      ：每个 $$…$$ 或 $…$ 片段（两份清单合并去重）
2. 比较方向：不涉及
3. 符号约定：无
4. 统计    ：计数 + 规则分级
5. 来源    ：auditor 的 p00_raw_data.json + Lead 的 _raw.json
6. 独立 n  ：1 片段 = 1 条（同文件同行同内容视为重复，去重）
7. 阈值    ：见下表
```

## 两份清单的口径差异（必须说明）

| 来源 | 片段数 | 覆盖文件数 | 差异原因 |
|---|---:|---:|---|
| auditor (`p00_raw_data.json`) | 171 | 19 | 正则抓 `$$…$$` 与 `$…$`，但**未抓 theory/ 下的多行公式块** |
| Lead (`_raw.json`) | 277 | 17 | 抓了 `$$…$$`（多行）与行内，覆盖 theory/ |
| **合并去重** | **448** | **19** | 取并集 |

**⇒ 单独用任一份都会漏。auditor 漏 theory/，Lead 漏 prompts/standards/reports 中的部分行内式。**

## 按文件分布（top 15）

| 文件 | 片段数 |
|---|---:|
| `theory/03-aqueous-speciation.md` | 44 |
| `theory/10-process.md` | 39 |
| `theory/11-statistics-uncertainty.md` | 38 |
| `theory/04-extraction-mechanisms.md` | 35 |
| `theory/06-molecular-properties.md` | 35 |
| `theory/12-screening-active-learning.md` | 34 |
| `theory/01-material-balance.md` | 32 |
| `theory/07-quantum-chemistry.md` | 32 |
| `MASTER_RESEARCH_PLAN.md` | 30 |
| `theory/05-coordination-hydration.md` | 30 |
| `theory/02-thermodynamic-foundations.md` | 28 |
| `theory/08-statistical-mechanics-md.md` | 28 |
| `theory/09-kinetics-transport.md` | 28 |
| `prompts/P00/PROMPT.md` | 4 |
| `prompts/P02/PROMPT.md` | 4 |

## 分级规则（可机器判定，本阶段只用这一条）

| 字段 | 取值 | 含义 |
|---|---|---|
| `status` | `UNVERIFIED` | **全部片段**：本轮未做任何独立推导或数值验证 |
| `derivation_ok` | `NOT_CHECKED` | 同上 |

**本轮不给 `VERIFIED` / `INVALID`**——给出即等于假装验证过。

## 逐条（**全部 448 条**）

| # | 文件 | 行 | 片段（截断 100 字符） | status | derivation_ok |
|---:|---|---:|---|---|---|
| 1 | `MASTER_RESEARCH_PLAN.md` | 271 | `$$S=\sum_i w_i s_i,\qquad 0\le s_i\le 5,\qquad \sum_i w_i=1$$` | UNVERIFIED | NOT_CHECKED |
| 2 | `MASTER_RESEARCH_PLAN.md` | 271 | `S=\sum_i w_i s_i,\qquad 0\le s_i\le 5,\qquad \sum_i w_i=1` | UNVERIFIED | NOT_CHECKED |
| 3 | `MASTER_RESEARCH_PLAN.md` | 412 | `$$D_M=\frac{C_{M,\mathrm{org}}}{C_{M,\mathrm{aq}}}\quad(\text{平衡浓度})$$` | UNVERIFIED | NOT_CHECKED |
| 4 | `MASTER_RESEARCH_PLAN.md` | 412 | `D_M=\frac{C_{M,\mathrm{org}}}{C_{M,\mathrm{aq}}}\quad(\text{平衡浓度})` | UNVERIFIED | NOT_CHECKED |
| 5 | `MASTER_RESEARCH_PLAN.md` | 414 | `$$E_M=\frac{D_M V_{\mathrm{org}}}{D_M V_{\mathrm{org}}+V_{\mathrm{aq}}}\times100\%$$` | UNVERIFIED | NOT_CHECKED |
| 6 | `MASTER_RESEARCH_PLAN.md` | 414 | `E_M=\frac{D_M V_{\mathrm{org}}}{D_M V_{\mathrm{org}}+V_{\mathrm{aq}}}\times100\%` | UNVERIFIED | NOT_CHECKED |
| 7 | `MASTER_RESEARCH_PLAN.md` | 416 | `$$\alpha_{A/B}=\frac{D_A}{D_B}\quad\Longleftrightarrow\quad \log\alpha=\log D_A-\log D_B$$` | UNVERIFIED | NOT_CHECKED |
| 8 | `MASTER_RESEARCH_PLAN.md` | 416 | `\alpha_{A/B}=\frac{D_A}{D_B}\quad\Longleftrightarrow\quad \log\alpha=\log D_A-\log D_B` | UNVERIFIED | NOT_CHECKED |
| 9 | `MASTER_RESEARCH_PLAN.md` | 427 | `$$\sigma_s^2=\sigma_A^2+\sigma_B^2-2\operatorname{Cov}(\log D_A,\log D_B)$$` | UNVERIFIED | NOT_CHECKED |
| 10 | `MASTER_RESEARCH_PLAN.md` | 427 | `\sigma_s^2=\sigma_A^2+\sigma_B^2-2\operatorname{Cov}(\log D_A,\log D_B)` | UNVERIFIED | NOT_CHECKED |
| 11 | `MASTER_RESEARCH_PLAN.md` | 450 | `$$M^{z+}+jL\rightleftharpoons ML_j^{z-jq},\qquad \beta_j=\frac{a_{ML_j}}{a_M a_L^j},\qquad a_i=\gamm` | UNVERIFIED | NOT_CHECKED |
| 12 | `MASTER_RESEARCH_PLAN.md` | 450 | `M^{z+}+jL\rightleftharpoons ML_j^{z-jq},\qquad \beta_j=\frac{a_{ML_j}}{a_M a_L^j},\qquad a_i=\gamma_` | UNVERIFIED | NOT_CHECKED |
| 13 | `MASTER_RESEARCH_PLAN.md` | 454 | `配体质子化（多元酸逐级解离）：$H_nL\rightleftharpoons H^+ + H_{n-1}L^-$` | UNVERIFIED | NOT_CHECKED |
| 14 | `MASTER_RESEARCH_PLAN.md` | 454 | `H_nL\rightleftharpoons H^+ + H_{n-1}L^-` | UNVERIFIED | NOT_CHECKED |
| 15 | `MASTER_RESEARCH_PLAN.md` | 457 | `$$2HL_{\mathrm{org}}\rightleftharpoons (HL)_{2,\mathrm{org}},\qquad K_{\mathrm{dim}}=\frac{a_{(HL)_2` | UNVERIFIED | NOT_CHECKED |
| 16 | `MASTER_RESEARCH_PLAN.md` | 457 | `2HL_{\mathrm{org}}\rightleftharpoons (HL)_{2,\mathrm{org}},\qquad K_{\mathrm{dim}}=\frac{a_{(HL)_2}}` | UNVERIFIED | NOT_CHECKED |
| 17 | `MASTER_RESEARCH_PLAN.md` | 461 | `$$M^{3+}_{\mathrm{aq}}+3HL_{\mathrm{org}}\rightleftharpoons ML_{3,\mathrm{org}}+3H^+_{\mathrm{aq}}$$` | UNVERIFIED | NOT_CHECKED |
| 18 | `MASTER_RESEARCH_PLAN.md` | 461 | `M^{3+}_{\mathrm{aq}}+3HL_{\mathrm{org}}\rightleftharpoons ML_{3,\mathrm{org}}+3H^+_{\mathrm{aq}}` | UNVERIFIED | NOT_CHECKED |
| 19 | `MASTER_RESEARCH_PLAN.md` | 465 | `$$D_M=\frac{\sum_i c_{M,i}^{\mathrm{org}}}{\sum_j c_{M,j}^{\mathrm{aq}}}$$` | UNVERIFIED | NOT_CHECKED |
| 20 | `MASTER_RESEARCH_PLAN.md` | 465 | `D_M=\frac{\sum_i c_{M,i}^{\mathrm{org}}}{\sum_j c_{M,j}^{\mathrm{aq}}}` | UNVERIFIED | NOT_CHECKED |
| 21 | `MASTER_RESEARCH_PLAN.md` | 467 | `pH 斜率分析：$\log D \approx \log K_{\mathrm{ex}}+q\log a_{HL}+q\,\mathrm{pH}+\text{修正项}$，**q 取决于实际反应**；只` | UNVERIFIED | NOT_CHECKED |
| 22 | `MASTER_RESEARCH_PLAN.md` | 467 | `\log D \approx \log K_{\mathrm{ex}}+q\log a_{HL}+q\,\mathrm{pH}+\text{修正项}` | UNVERIFIED | NOT_CHECKED |
| 23 | `MASTER_RESEARCH_PLAN.md` | 533 | `$$\Delta G=\Delta G_{\mathrm{dehydration}}+\Delta G_{\mathrm{coordination}}+\Delta G_{\mathrm{reorga` | UNVERIFIED | NOT_CHECKED |
| 24 | `MASTER_RESEARCH_PLAN.md` | 533 | `\Delta G=\Delta G_{\mathrm{dehydration}}+\Delta G_{\mathrm{coordination}}+\Delta G_{\mathrm{reorgani` | UNVERIFIED | NOT_CHECKED |
| 25 | `MASTER_RESEARCH_PLAN.md` | 561 | `- **Model C 物理+ML 混合**：$\hat y=\hat y_{\mathrm{phys}}+f_{\mathrm{ML}}(x_{\mathrm{residual}})$` | UNVERIFIED | NOT_CHECKED |
| 26 | `MASTER_RESEARCH_PLAN.md` | 561 | `\hat y=\hat y_{\mathrm{phys}}+f_{\mathrm{ML}}(x_{\mathrm{residual}})` | UNVERIFIED | NOT_CHECKED |
| 27 | `MASTER_RESEARCH_PLAN.md` | 608 | `$$\mathbf f(x)=[\log\alpha,\ E_{\mathrm{target}},\ Q_{\mathrm{loading}},\ Q_{\mathrm{stripping}},\ Q` | UNVERIFIED | NOT_CHECKED |
| 28 | `MASTER_RESEARCH_PLAN.md` | 608 | `\mathbf f(x)=[\log\alpha,\ E_{\mathrm{target}},\ Q_{\mathrm{loading}},\ Q_{\mathrm{stripping}},\ Q_{` | UNVERIFIED | NOT_CHECKED |
| 29 | `MASTER_RESEARCH_PLAN.md` | 777 | `$$\alpha_{\mathrm{Nd/Pr}}=\frac{D_{\mathrm{Nd}}}{D_{\mathrm{Pr}}}$$` | UNVERIFIED | NOT_CHECKED |
| 30 | `MASTER_RESEARCH_PLAN.md` | 777 | `\alpha_{\mathrm{Nd/Pr}}=\frac{D_{\mathrm{Nd}}}{D_{\mathrm{Pr}}}` | UNVERIFIED | NOT_CHECKED |
| 31 | `prompts/P00/PROMPT.md` | 59 | `- `has_formula`：是否含数学公式（`$$` 或 LaTeX 行内）` | UNVERIFIED | NOT_CHECKED |
| 32 | `prompts/P00/PROMPT.md` | 59 | `` 或 LaTeX 行内） - `has_reference_list`：是否有参考文献段 - `has_worked_example`：是否有可复算的数值示例 - `duplicate_of`：与哪` | UNVERIFIED | NOT_CHECKED |
| 33 | `prompts/P00/PROMPT.md` | 70 | `**枚举**所有出现在 `.md` 中的公式（`$$...$$` 与 `$...$`）。对每个公式给出：` | UNVERIFIED | NOT_CHECKED |
| 34 | `prompts/P00/PROMPT.md` | 70 | `...` | UNVERIFIED | NOT_CHECKED |
| 35 | `prompts/P02/PROMPT.md` | 53 | `$$S=\sum_i w_i s_i,\qquad 0\le s_i\le 5,\qquad \sum_i w_i=1$$` | UNVERIFIED | NOT_CHECKED |
| 36 | `prompts/P02/PROMPT.md` | 53 | `S=\sum_i w_i s_i,\qquad 0\le s_i\le 5,\qquad \sum_i w_i=1` | UNVERIFIED | NOT_CHECKED |
| 37 | `prompts/P02/PROMPT.md` | 55 | `**每项 $s_i$ 必须可核查**：` | UNVERIFIED | NOT_CHECKED |
| 38 | `prompts/P02/PROMPT.md` | 55 | `s_i` | UNVERIFIED | NOT_CHECKED |
| 39 | `reports/decision.md` | 228 | `\| 判断某对是否「近简并」（低 $\lvert\Delta\log D\rvert$）\| 把 D21 的 R²=0.99 当作实验侧结论（那是计算侧）\|` | UNVERIFIED | NOT_CHECKED |
| 40 | `reports/decision.md` | 228 | `\lvert\Delta\log D\rvert` | UNVERIFIED | NOT_CHECKED |
| 41 | `reports/setup.md` | 40 | `\| 侧车位置 \| `$DSH_HOME/dsh-team-conductor/teams/<rootSessionId>.json`；本 Team 根 = `session-0a520c9c-b9` | UNVERIFIED | NOT_CHECKED |
| 42 | `standards/AGENT_TEAM_PROTOCOL.md` | 36 | `插件侧车位于 $DSH_HOME/dsh-team-conductor/teams/<rootSessionId>.json。备份时考虑该目录与 Workspace。不得手改运行中的侧车；损坏应暂停并` | UNVERIFIED | NOT_CHECKED |
| 43 | `theory/01-material-balance.md` | 7 | `设 $V_a,V_o$ 为平衡后相体积（L），$C_{M,a},C_{M,o}$ 为金属总分析浓度（mol/L），$n_{M,0}$ 为初始总物质的量（mol）。无其他损失时：` | UNVERIFIED | NOT_CHECKED |
| 44 | `theory/01-material-balance.md` | 7 | `V_a,V_o` | UNVERIFIED | NOT_CHECKED |
| 45 | `theory/01-material-balance.md` | 7 | `C_{M,a},C_{M,o}` | UNVERIFIED | NOT_CHECKED |
| 46 | `theory/01-material-balance.md` | 7 | `n_{M,0}` | UNVERIFIED | NOT_CHECKED |
| 47 | `theory/01-material-balance.md` | 9 | `$$n_{M,0}=V_aC_{M,a}+V_oC_{M,o}.$$` | UNVERIFIED | NOT_CHECKED |
| 48 | `theory/01-material-balance.md` | 9 | `n_{M,0}=V_aC_{M,a}+V_oC_{M,o}.` | UNVERIFIED | NOT_CHECKED |
| 49 | `theory/01-material-balance.md` | 13 | `$$R_{MB}=100\%\frac{V_aC_{M,a}+V_oC_{M,o}+n_{M,other}}{n_{M,0}}.$$` | UNVERIFIED | NOT_CHECKED |
| 50 | `theory/01-material-balance.md` | 13 | `R_{MB}=100\%\frac{V_aC_{M,a}+V_oC_{M,o}+n_{M,other}}{n_{M,0}}.` | UNVERIFIED | NOT_CHECKED |
| 51 | `theory/01-material-balance.md` | 19 | `$$D_M=C_{M,o}/C_{M,a},\quad r=V_o/V_a,\quad e_M=\frac{D_Mr}{1+D_Mr}.$$` | UNVERIFIED | NOT_CHECKED |
| 52 | `theory/01-material-balance.md` | 19 | `D_M=C_{M,o}/C_{M,a},\quad r=V_o/V_a,\quad e_M=\frac{D_Mr}{1+D_Mr}.` | UNVERIFIED | NOT_CHECKED |
| 53 | `theory/01-material-balance.md` | 21 | `$e$ 为0–1分数，百分数 E=100e。由守恒直接得到 $D_M=e_M/[r(1-e_M)]$、$C_{M,a}=n_{M,0}/(V_a+D_MV_o)$。仅在金属最初全在水相、无损失且使用实` | UNVERIFIED | NOT_CHECKED |
| 54 | `theory/01-material-balance.md` | 21 | `为0–1分数，百分数 E=100e。由守恒直接得到` | UNVERIFIED | NOT_CHECKED |
| 55 | `theory/01-material-balance.md` | 21 | `C_{M,a}=n_{M,0}/(V_a+D_MV_o)` | UNVERIFIED | NOT_CHECKED |
| 56 | `theory/01-material-balance.md` | 25 | `$$\alpha_{A/B}=D_A/D_B,\quad s_{A/B}=\log_{10}D_A-\log_{10}D_B.$$` | UNVERIFIED | NOT_CHECKED |
| 57 | `theory/01-material-balance.md` | 25 | `\alpha_{A/B}=D_A/D_B,\quad s_{A/B}=\log_{10}D_A-\log_{10}D_B.` | UNVERIFIED | NOT_CHECKED |
| 58 | `theory/01-material-balance.md` | 27 | `固定目标 A 时允许 s 为负，交换方向时 $s_{B/A}=-s_{A/B}$。共存同条件时 $\alpha=(C_{A,o}/C_{B,o})/(C_{A,a}/C_{B,a})$。单金属实验的同` | UNVERIFIED | NOT_CHECKED |
| 59 | `theory/01-material-balance.md` | 27 | `s_{B/A}=-s_{A/B}` | UNVERIFIED | NOT_CHECKED |
| 60 | `theory/01-material-balance.md` | 27 | `\alpha=(C_{A,o}/C_{B,o})/(C_{A,a}/C_{B,a})` | UNVERIFIED | NOT_CHECKED |
| 61 | `theory/01-material-balance.md` | 31 | `若仅 A、B，初始摩尔数为 $n_A,n_B$：` | UNVERIFIED | NOT_CHECKED |
| 62 | `theory/01-material-balance.md` | 31 | `n_A,n_B` | UNVERIFIED | NOT_CHECKED |
| 63 | `theory/01-material-balance.md` | 33 | `$$x_{A,o}=\frac{n_Ae_A}{n_Ae_A+n_Be_B},\quad F_A=\frac{x_{A,o}}{n_A/(n_A+n_B)}.$$` | UNVERIFIED | NOT_CHECKED |
| 64 | `theory/01-material-balance.md` | 33 | `x_{A,o}=\frac{n_Ae_A}{n_Ae_A+n_Be_B},\quad F_A=\frac{x_{A,o}}{n_A/(n_A+n_B)}.` | UNVERIFIED | NOT_CHECKED |
| 65 | `theory/01-material-balance.md` | 39 | `令 $x=\log_{10}D$：` | UNVERIFIED | NOT_CHECKED |
| 66 | `theory/01-material-balance.md` | 39 | `x=\log_{10}D` | UNVERIFIED | NOT_CHECKED |
| 67 | `theory/01-material-balance.md` | 41 | `$$\frac{\partial e}{\partial x}=\ln10\,e(1-e),\quad \frac{\partial x}{\partial e}=\frac1{\ln10\,e(1-` | UNVERIFIED | NOT_CHECKED |
| 68 | `theory/01-material-balance.md` | 41 | `\frac{\partial e}{\partial x}=\ln10\,e(1-e),\quad \frac{\partial x}{\partial e}=\frac1{\ln10\,e(1-e)` | UNVERIFIED | NOT_CHECKED |
| 69 | `theory/01-material-balance.md` | 47 | `各级 D 不变、使用新鲜有机相、第 i 级相体积比 $r_i$ 时，残留分数 $f_{a,N}=\prod_i(1+Dr_i)^{-1}$。相同总比 $r_T$ 等分 N 级：` | UNVERIFIED | NOT_CHECKED |
| 70 | `theory/01-material-balance.md` | 47 | `r_i` | UNVERIFIED | NOT_CHECKED |
| 71 | `theory/01-material-balance.md` | 47 | `f_{a,N}=\prod_i(1+Dr_i)^{-1}` | UNVERIFIED | NOT_CHECKED |
| 72 | `theory/01-material-balance.md` | 47 | `r_T` | UNVERIFIED | NOT_CHECKED |
| 73 | `theory/01-material-balance.md` | 49 | `$$f_{a,N}=(1+Dr_T/N)^{-N}\to e^{-Dr_T}.$$` | UNVERIFIED | NOT_CHECKED |
| 74 | `theory/01-material-balance.md` | 49 | `f_{a,N}=(1+Dr_T/N)^{-N}\to e^{-Dr_T}.` | UNVERIFIED | NOT_CHECKED |
| 75 | `theory/02-thermodynamic-foundations.md` | 7 | `$$\mu_i=\mu_i^\circ+RT\ln a_i,\quad \Delta_rG=\sum_i\nu_i\mu_i=\Delta_rG^\circ+RT\ln Q,\quad Q=\prod` | UNVERIFIED | NOT_CHECKED |
| 76 | `theory/02-thermodynamic-foundations.md` | 7 | `\mu_i=\mu_i^\circ+RT\ln a_i,\quad \Delta_rG=\sum_i\nu_i\mu_i=\Delta_rG^\circ+RT\ln Q,\quad Q=\prod_i` | UNVERIFIED | NOT_CHECKED |
| 77 | `theory/02-thermodynamic-foundations.md` | 9 | `产物计量数正，反应物负。活度无量纲，浓度尺度 $a_i=\gamma_i c_i/c^\circ$。平衡时 Q=K：` | UNVERIFIED | NOT_CHECKED |
| 78 | `theory/02-thermodynamic-foundations.md` | 9 | `a_i=\gamma_i c_i/c^\circ` | UNVERIFIED | NOT_CHECKED |
| 79 | `theory/02-thermodynamic-foundations.md` | 11 | `$$\Delta_rG^\circ=-RT\ln K=-RT\ln10\log_{10}K.$$` | UNVERIFIED | NOT_CHECKED |
| 80 | `theory/02-thermodynamic-foundations.md` | 11 | `\Delta_rG^\circ=-RT\ln K=-RT\ln10\log_{10}K.` | UNVERIFIED | NOT_CHECKED |
| 81 | `theory/02-thermodynamic-foundations.md` | 17 | `同一中性物种 X：$X_a\rightleftharpoons X_o$，$K_{tr}=a_{X,o}/a_{X,a}$，$\Delta G_{tr}^\circ=\mu_{X,o}^\circ-\` | UNVERIFIED | NOT_CHECKED |
| 82 | `theory/02-thermodynamic-foundations.md` | 17 | `X_a\rightleftharpoons X_o` | UNVERIFIED | NOT_CHECKED |
| 83 | `theory/02-thermodynamic-foundations.md` | 17 | `K_{tr}=a_{X,o}/a_{X,a}` | UNVERIFIED | NOT_CHECKED |
| 84 | `theory/02-thermodynamic-foundations.md` | 17 | `\Delta G_{tr}^\circ=\mu_{X,o}^\circ-\mu_{X,a}^\circ` | UNVERIFIED | NOT_CHECKED |
| 85 | `theory/02-thermodynamic-foundations.md` | 17 | `K_{tr}=(\gamma_o/\gamma_a)D_X` | UNVERIFIED | NOT_CHECKED |
| 86 | `theory/02-thermodynamic-foundations.md` | 17 | `\tilde\mu_i=\mu_i+z_iF\phi` | UNVERIFIED | NOT_CHECKED |
| 87 | `theory/02-thermodynamic-foundations.md` | 21 | `同价态、同计量简化反应：$AL_n(o)+B(a)\rightleftharpoons BL_n(o)+A(a)$。` | UNVERIFIED | NOT_CHECKED |
| 88 | `theory/02-thermodynamic-foundations.md` | 21 | `AL_n(o)+B(a)\rightleftharpoons BL_n(o)+A(a)` | UNVERIFIED | NOT_CHECKED |
| 89 | `theory/02-thermodynamic-foundations.md` | 23 | `$$\Delta G_{ex}^\circ=G^\circ(BL_n,o)+G^\circ(A,a)-G^\circ(AL_n,o)-G^\circ(B,a).$$` | UNVERIFIED | NOT_CHECKED |
| 90 | `theory/02-thermodynamic-foundations.md` | 23 | `\Delta G_{ex}^\circ=G^\circ(BL_n,o)+G^\circ(A,a)-G^\circ(AL_n,o)-G^\circ(B,a).` | UNVERIFIED | NOT_CHECKED |
| 91 | `theory/02-thermodynamic-foundations.md` | 25 | `若配体、质子、阴离子计量相同且主物种与活度近似成立，$K_{ex}=K_B/K_A\approx D_B/D_A$，故` | UNVERIFIED | NOT_CHECKED |
| 92 | `theory/02-thermodynamic-foundations.md` | 25 | `K_{ex}=K_B/K_A\approx D_B/D_A` | UNVERIFIED | NOT_CHECKED |
| 93 | `theory/02-thermodynamic-foundations.md` | 27 | `$$\Delta G_{ex}^\circ\approx RT\ln\alpha_{A/B}.$$` | UNVERIFIED | NOT_CHECKED |
| 94 | `theory/02-thermodynamic-foundations.md` | 27 | `\Delta G_{ex}^\circ\approx RT\ln\alpha_{A/B}.` | UNVERIFIED | NOT_CHECKED |
| 95 | `theory/02-thermodynamic-foundations.md` | 33 | `$$\Delta G_{rxn,sol}^\circ=\Delta G_{rxn,gas}^\circ+\sum_i\nu_i\Delta G_{solv,i}^\circ+\Delta G_{std` | UNVERIFIED | NOT_CHECKED |
| 96 | `theory/02-thermodynamic-foundations.md` | 33 | `\Delta G_{rxn,sol}^\circ=\Delta G_{rxn,gas}^\circ+\sum_i\nu_i\Delta G_{solv,i}^\circ+\Delta G_{std}^` | UNVERIFIED | NOT_CHECKED |
| 97 | `theory/02-thermodynamic-foundations.md` | 39 | `$$\Delta G^\circ=\Delta H^\circ-T\Delta S^\circ,\quad \frac{d\ln K}{dT}=\frac{\Delta H^\circ}{RT^2}.` | UNVERIFIED | NOT_CHECKED |
| 98 | `theory/02-thermodynamic-foundations.md` | 39 | `\Delta G^\circ=\Delta H^\circ-T\Delta S^\circ,\quad \frac{d\ln K}{dT}=\frac{\Delta H^\circ}{RT^2}.` | UNVERIFIED | NOT_CHECKED |
| 99 | `theory/02-thermodynamic-foundations.md` | 41 | `ΔH 恒定时 $\ln(K_2/K_1)=-\Delta H^\circ/R(1/T_2-1/T_1)$。条件 D 拟合通常只能得到表观焓。若 ΔCp 近似常量：$\Delta H(T)=\Delta` | UNVERIFIED | NOT_CHECKED |
| 100 | `theory/02-thermodynamic-foundations.md` | 41 | `\ln(K_2/K_1)=-\Delta H^\circ/R(1/T_2-1/T_1)` | UNVERIFIED | NOT_CHECKED |
| 101 | `theory/02-thermodynamic-foundations.md` | 41 | `\Delta H(T)=\Delta H(T_0)+\Delta C_p(T-T_0)` | UNVERIFIED | NOT_CHECKED |
| 102 | `theory/02-thermodynamic-foundations.md` | 41 | `\Delta S(T)=\Delta S(T_0)+\Delta C_p\ln(T/T_0)` | UNVERIFIED | NOT_CHECKED |
| 103 | `theory/03-aqueous-speciation.md` | 7 | `$pH=-\log_{10}a_{H^+}$；水活度近似1时 $K_w=a_{H^+}a_{OH^-}$。高盐及高酸时检查水活度、温度及 pH 标度；中性 pH 不总是7。` | UNVERIFIED | NOT_CHECKED |
| 104 | `theory/03-aqueous-speciation.md` | 7 | `pH=-\log_{10}a_{H^+}` | UNVERIFIED | NOT_CHECKED |
| 105 | `theory/03-aqueous-speciation.md` | 7 | `K_w=a_{H^+}a_{OH^-}` | UNVERIFIED | NOT_CHECKED |
| 106 | `theory/03-aqueous-speciation.md` | 11 | `$H_nL$ 逐级解离常数 $K_1,...,K_n$；理想或固定离子强度浓度型常数下 $h=[H^+]/c^\circ$，$P_j=\prod_{i=1}^jK_i$、$P_0=1$：` | UNVERIFIED | NOT_CHECKED |
| 107 | `theory/03-aqueous-speciation.md` | 11 | `H_nL` | UNVERIFIED | NOT_CHECKED |
| 108 | `theory/03-aqueous-speciation.md` | 11 | `K_1,...,K_n` | UNVERIFIED | NOT_CHECKED |
| 109 | `theory/03-aqueous-speciation.md` | 11 | `h=[H^+]/c^\circ` | UNVERIFIED | NOT_CHECKED |
| 110 | `theory/03-aqueous-speciation.md` | 11 | `P_j=\prod_{i=1}^jK_i` | UNVERIFIED | NOT_CHECKED |
| 111 | `theory/03-aqueous-speciation.md` | 11 | `P_0=1` | UNVERIFIED | NOT_CHECKED |
| 112 | `theory/03-aqueous-speciation.md` | 13 | `$$f_j=\frac{P_j h^{n-j}}{\sum_{k=0}^nP_kh^{n-k}}.$$` | UNVERIFIED | NOT_CHECKED |
| 113 | `theory/03-aqueous-speciation.md` | 13 | `f_j=\frac{P_j h^{n-j}}{\sum_{k=0}^nP_kh^{n-k}}.` | UNVERIFIED | NOT_CHECKED |
| 114 | `theory/03-aqueous-speciation.md` | 15 | `j 为失去质子数，$\sum f_j=1$。二元酸完全去质子化比例 $K_1K_2/(h^2+K_1h+K_1K_2)$。这是未络合配体池的分布，不是含金属配合物的总池。` | UNVERIFIED | NOT_CHECKED |
| 115 | `theory/03-aqueous-speciation.md` | 15 | `\sum f_j=1` | UNVERIFIED | NOT_CHECKED |
| 116 | `theory/03-aqueous-speciation.md` | 15 | `K_1K_2/(h^2+K_1h+K_1K_2)` | UNVERIFIED | NOT_CHECKED |
| 117 | `theory/03-aqueous-speciation.md` | 19 | `$$K_j=\frac{a_{ML_j}}{a_{ML_{j-1}}a_L},\quad \beta_j=\prod_{i=1}^jK_i.$$` | UNVERIFIED | NOT_CHECKED |
| 118 | `theory/03-aqueous-speciation.md` | 19 | `K_j=\frac{a_{ML_j}}{a_{ML_{j-1}}a_L},\quad \beta_j=\prod_{i=1}^jK_i.` | UNVERIFIED | NOT_CHECKED |
| 119 | `theory/03-aqueous-speciation.md` | 21 | `固定离子强度浓度常数（浓度统一除以标准浓度）下，结合多项式 $P_M=1+\sum_j\beta_j l^j$：` | UNVERIFIED | NOT_CHECKED |
| 120 | `theory/03-aqueous-speciation.md` | 21 | `P_M=1+\sum_j\beta_j l^j` | UNVERIFIED | NOT_CHECKED |
| 121 | `theory/03-aqueous-speciation.md` | 23 | `$$f_M=1/P_M,\quad f_{ML_j}=\beta_jl^j/P_M,\quad \bar n=\partial\ln P_M/\partial\ln l=\sum_jjf_{ML_j}` | UNVERIFIED | NOT_CHECKED |
| 122 | `theory/03-aqueous-speciation.md` | 23 | `f_M=1/P_M,\quad f_{ML_j}=\beta_jl^j/P_M,\quad \bar n=\partial\ln P_M/\partial\ln l=\sum_jjf_{ML_j}.` | UNVERIFIED | NOT_CHECKED |
| 123 | `theory/03-aqueous-speciation.md` | 29 | `$M^{z+}+qH_2O\rightleftharpoons M(OH)_q^{(z-q)+}+qH^+$，水活度近似1时 $a_{M(OH)_q}/a_M=K_q^h/a_H^q$。单核、固定活度` | UNVERIFIED | NOT_CHECKED |
| 124 | `theory/03-aqueous-speciation.md` | 29 | `M^{z+}+qH_2O\rightleftharpoons M(OH)_q^{(z-q)+}+qH^+` | UNVERIFIED | NOT_CHECKED |
| 125 | `theory/03-aqueous-speciation.md` | 29 | `a_{M(OH)_q}/a_M=K_q^h/a_H^q` | UNVERIFIED | NOT_CHECKED |
| 126 | `theory/03-aqueous-speciation.md` | 31 | `$$B_M=1+\sum_qK_q^hh^{-q}+\sum_j\beta_{MX_j}x^j+\cdots,\quad f_{M,free}=1/B_M.$$` | UNVERIFIED | NOT_CHECKED |
| 127 | `theory/03-aqueous-speciation.md` | 31 | `B_M=1+\sum_qK_q^hh^{-q}+\sum_j\beta_{MX_j}x^j+\cdots,\quad f_{M,free}=1/B_M.` | UNVERIFIED | NOT_CHECKED |
| 128 | `theory/03-aqueous-speciation.md` | 33 | `混合配位及聚核需要显式加入。若只考虑目标 ML，定义未形成 ML 的金属、配体分析池，$K'_{ML}=K_{ML}f_{M,free}f_{L,free}$（浓度常数定义一致）。该式不是任意多物种体` | UNVERIFIED | NOT_CHECKED |
| 129 | `theory/03-aqueous-speciation.md` | 33 | `K'_{ML}=K_{ML}f_{M,free}f_{L,free}` | UNVERIFIED | NOT_CHECKED |
| 130 | `theory/03-aqueous-speciation.md` | 37 | `A、B 与 L 形成1:1络合，浓度型 K 单位 L/mol。$[A]=A_T/(1+K_A[L])$、$[B]=B_T/(1+K_B[L])$：` | UNVERIFIED | NOT_CHECKED |
| 131 | `theory/03-aqueous-speciation.md` | 37 | `[A]=A_T/(1+K_A[L])` | UNVERIFIED | NOT_CHECKED |
| 132 | `theory/03-aqueous-speciation.md` | 37 | `[B]=B_T/(1+K_B[L])` | UNVERIFIED | NOT_CHECKED |
| 133 | `theory/03-aqueous-speciation.md` | 39 | `$$L_T=[L]+\frac{A_TK_A[L]}{1+K_A[L]}+\frac{B_TK_B[L]}{1+K_B[L]}.$$` | UNVERIFIED | NOT_CHECKED |
| 134 | `theory/03-aqueous-speciation.md` | 39 | `L_T=[L]+\frac{A_TK_A[L]}{1+K_A[L]}+\frac{B_TK_B[L]}{1+K_B[L]}.` | UNVERIFIED | NOT_CHECKED |
| 135 | `theory/03-aqueous-speciation.md` | 41 | `在 [0,L_T] 二分求根，验证金属、配体质量闭合。更复杂体系联立元素守恒 $T_E=\sum_i n_{E,i}c_i$ 与电中性 $\sum_i z_ic_i=0$。固定 pH 时明确外部缓冲及` | UNVERIFIED | NOT_CHECKED |
| 136 | `theory/03-aqueous-speciation.md` | 41 | `T_E=\sum_i n_{E,i}c_i` | UNVERIFIED | NOT_CHECKED |
| 137 | `theory/03-aqueous-speciation.md` | 41 | `\sum_i z_ic_i=0` | UNVERIFIED | NOT_CHECKED |
| 138 | `theory/03-aqueous-speciation.md` | 45 | `质量摩尔浓度尺度（mol/kg）$I=\frac12\sum_i m_i z_i^2$，Debye–Hückel 极限定律 $\log_{10}\gamma_i=-Az_i^2\sqrt I$，Dav` | UNVERIFIED | NOT_CHECKED |
| 139 | `theory/03-aqueous-speciation.md` | 45 | `I=\frac12\sum_i m_i z_i^2` | UNVERIFIED | NOT_CHECKED |
| 140 | `theory/03-aqueous-speciation.md` | 45 | `\log_{10}\gamma_i=-Az_i^2\sqrt I` | UNVERIFIED | NOT_CHECKED |
| 141 | `theory/03-aqueous-speciation.md` | 47 | `$$\log_{10}\gamma_i=-Az_i^2\left(\frac{\sqrt I}{1+\sqrt I}-0.3I\right).$$` | UNVERIFIED | NOT_CHECKED |
| 142 | `theory/03-aqueous-speciation.md` | 47 | `\log_{10}\gamma_i=-Az_i^2\left(\frac{\sqrt I}{1+\sqrt I}-0.3I\right).` | UNVERIFIED | NOT_CHECKED |
| 143 | `theory/03-aqueous-speciation.md` | 53 | `$M(OH)_z(s)\rightleftharpoons M^{z+}+zOH^-$，$K_{sp}=a_Ma_{OH}^z$，$SI=\log_{10}(IAP/K_{sp})$。SI>0 为过饱` | UNVERIFIED | NOT_CHECKED |
| 144 | `theory/03-aqueous-speciation.md` | 53 | `M(OH)_z(s)\rightleftharpoons M^{z+}+zOH^-` | UNVERIFIED | NOT_CHECKED |
| 145 | `theory/03-aqueous-speciation.md` | 53 | `K_{sp}=a_Ma_{OH}^z` | UNVERIFIED | NOT_CHECKED |
| 146 | `theory/03-aqueous-speciation.md` | 53 | `SI=\log_{10}(IAP/K_{sp})` | UNVERIFIED | NOT_CHECKED |
| 147 | `theory/04-extraction-mechanisms.md` | 9 | `$$M^{z+}_a+(z+m)HA_o\rightleftharpoons MA_z(HA)_m{}_o+zH^+_a.$$` | UNVERIFIED | NOT_CHECKED |
| 148 | `theory/04-extraction-mechanisms.md` | 9 | `M^{z+}_a+(z+m)HA_o\rightleftharpoons MA_z(HA)_m{}_o+zH^+_a.` | UNVERIFIED | NOT_CHECKED |
| 149 | `theory/04-extraction-mechanisms.md` | 11 | `水相自由金属分数 f_M 已知且活度系数近似恒定时，$D_M\approx K_cf_M[HA]^{z+m}[H^+]^{-z}$。K_c 单位随计量变化，标准化活度 K 无量纲。m 为额外中性酸配位` | UNVERIFIED | NOT_CHECKED |
| 150 | `theory/04-extraction-mechanisms.md` | 11 | `D_M\approx K_cf_M[HA]^{z+m}[H^+]^{-z}` | UNVERIFIED | NOT_CHECKED |
| 151 | `theory/04-extraction-mechanisms.md` | 15 | `$2HA\rightleftharpoons(HA)_2$，$K_d=[(HA)_2]/[HA]^2$；忽略负载及其他聚集时，$C_T=x+2K_dx^2$，$x=[HA]$：` | UNVERIFIED | NOT_CHECKED |
| 152 | `theory/04-extraction-mechanisms.md` | 15 | `2HA\rightleftharpoons(HA)_2` | UNVERIFIED | NOT_CHECKED |
| 153 | `theory/04-extraction-mechanisms.md` | 15 | `K_d=[(HA)_2]/[HA]^2` | UNVERIFIED | NOT_CHECKED |
| 154 | `theory/04-extraction-mechanisms.md` | 15 | `C_T=x+2K_dx^2` | UNVERIFIED | NOT_CHECKED |
| 155 | `theory/04-extraction-mechanisms.md` | 15 | `x=[HA]` | UNVERIFIED | NOT_CHECKED |
| 156 | `theory/04-extraction-mechanisms.md` | 17 | `$$x=\frac{2C_T}{1+\sqrt{1+8K_dC_T}}.$$` | UNVERIFIED | NOT_CHECKED |
| 157 | `theory/04-extraction-mechanisms.md` | 17 | `x=\frac{2C_T}{1+\sqrt{1+8K_dC_T}}.` | UNVERIFIED | NOT_CHECKED |
| 158 | `theory/04-extraction-mechanisms.md` | 19 | `$K_d\to0$ 时趋于 C_T；二聚占酸单元分数 $2K_dx^2/C_T$。高负载须加金属配合物消耗项。` | UNVERIFIED | NOT_CHECKED |
| 159 | `theory/04-extraction-mechanisms.md` | 19 | `K_d\to0` | UNVERIFIED | NOT_CHECKED |
| 160 | `theory/04-extraction-mechanisms.md` | 19 | `2K_dx^2/C_T` | UNVERIFIED | NOT_CHECKED |
| 161 | `theory/04-extraction-mechanisms.md` | 23 | `$M^{z+}_a+zX^-_a+nL_o\rightleftharpoons MX_zL_n(o)$，简化 $D_M\approx K_cf_M[X^-]^z[L]^n$。另一类 $QX_o+[MX` | UNVERIFIED | NOT_CHECKED |
| 162 | `theory/04-extraction-mechanisms.md` | 23 | `M^{z+}_a+zX^-_a+nL_o\rightleftharpoons MX_zL_n(o)` | UNVERIFIED | NOT_CHECKED |
| 163 | `theory/04-extraction-mechanisms.md` | 23 | `D_M\approx K_cf_M[X^-]^z[L]^n` | UNVERIFIED | NOT_CHECKED |
| 164 | `theory/04-extraction-mechanisms.md` | 23 | `QX_o+[MX_{z+1}]^-_a\rightleftharpoons Q[MX_{z+1}]_o+X^-_a` | UNVERIFIED | NOT_CHECKED |
| 165 | `theory/04-extraction-mechanisms.md` | 27 | `$$\log D=b+\nu_HpH+n\log a_L.$$` | UNVERIFIED | NOT_CHECKED |
| 166 | `theory/04-extraction-mechanisms.md` | 27 | `\log D=b+\nu_HpH+n\log a_L.` | UNVERIFIED | NOT_CHECKED |
| 167 | `theory/04-extraction-mechanisms.md` | 31 | `$$pH_{50}=(-\log r-b-n\log a_L)/\nu_H.$$` | UNVERIFIED | NOT_CHECKED |
| 168 | `theory/04-extraction-mechanisms.md` | 31 | `pH_{50}=(-\log r-b-n\log a_L)/\nu_H.` | UNVERIFIED | NOT_CHECKED |
| 169 | `theory/04-extraction-mechanisms.md` | 33 | `若两金属斜率相同 k、其他条件一致，则 $s_{A/B}=k(pH_{50,B}-pH_{50,A})$。总浓度斜率受二聚、耗竭影响；整数斜率也不唯一证明配位构型。` | UNVERIFIED | NOT_CHECKED |
| 170 | `theory/04-extraction-mechanisms.md` | 33 | `s_{A/B}=k(pH_{50,B}-pH_{50,A})` | UNVERIFIED | NOT_CHECKED |
| 171 | `theory/04-extraction-mechanisms.md` | 37 | `若 $D=\sum_jD_j$ 且 $D_j=c_j10^{\nu_jpH}a_L^{n_j}$、其他变量固定，则` | UNVERIFIED | NOT_CHECKED |
| 172 | `theory/04-extraction-mechanisms.md` | 37 | `D=\sum_jD_j` | UNVERIFIED | NOT_CHECKED |
| 173 | `theory/04-extraction-mechanisms.md` | 37 | `D_j=c_j10^{\nu_jpH}a_L^{n_j}` | UNVERIFIED | NOT_CHECKED |
| 174 | `theory/04-extraction-mechanisms.md` | 39 | `$$\frac{d\log D}{dpH}=\sum_jw_j\nu_j,\quad w_j=D_j/D.$$` | UNVERIFIED | NOT_CHECKED |
| 175 | `theory/04-extraction-mechanisms.md` | 39 | `\frac{d\log D}{dpH}=\sum_jw_j\nu_j,\quad w_j=D_j/D.` | UNVERIFIED | NOT_CHECKED |
| 176 | `theory/04-extraction-mechanisms.md` | 45 | `经验协同指标 $S=D_{mix}/(D_{L_1}+D_{L_2})$，仅在明确单剂浓度基准和同条件比较下有意义；不是通用平衡常数，S>1 不证明微观机制或更高选择性。` | UNVERIFIED | NOT_CHECKED |
| 177 | `theory/04-extraction-mechanisms.md` | 45 | `S=D_{mix}/(D_{L_1}+D_{L_2})` | UNVERIFIED | NOT_CHECKED |
| 178 | `theory/04-extraction-mechanisms.md` | 47 | `$$C_{L,T}=[HA]+2[(HA)_2]+\sum_{M,j}n_{Mj}[ML_j]_o.$$` | UNVERIFIED | NOT_CHECKED |
| 179 | `theory/04-extraction-mechanisms.md` | 47 | `C_{L,T}=[HA]+2[(HA)_2]+\sum_{M,j}n_{Mj}[ML_j]_o.` | UNVERIFIED | NOT_CHECKED |
| 180 | `theory/04-extraction-mechanisms.md` | 49 | `每金属消耗 n 个酸单元时，单金属理论负载上界 $C_{M,o}\le C_{L,T}/n$，实际可能更低。共存竞争负载使 D 改变，需要联立两相守恒。` | UNVERIFIED | NOT_CHECKED |
| 181 | `theory/04-extraction-mechanisms.md` | 49 | `C_{M,o}\le C_{L,T}/n` | UNVERIFIED | NOT_CHECKED |
| 182 | `theory/05-coordination-hydration.md` | 7 | `过渡金属常见离子近似 d 电子数 = 族序数 − 氧化态（需核对实际电子构型）。镧系 Ln³⁺ 的形式 4f 数依 La³⁺=4f⁰ 至 Lu³⁺=4f¹⁴ 增加。自旋多重度 $2S+1$，纯自旋态 ` | UNVERIFIED | NOT_CHECKED |
| 183 | `theory/05-coordination-hydration.md` | 7 | `2S+1` | UNVERIFIED | NOT_CHECKED |
| 184 | `theory/05-coordination-hydration.md` | 7 | `\langle S^2\rangle=S(S+1)` | UNVERIFIED | NOT_CHECKED |
| 185 | `theory/05-coordination-hydration.md` | 7 | `S=n/2` | UNVERIFIED | NOT_CHECKED |
| 186 | `theory/05-coordination-hydration.md` | 7 | `\mu=\sqrt{n(n+2)}\mu_B` | UNVERIFIED | NOT_CHECKED |
| 187 | `theory/05-coordination-hydration.md` | 11 | `$$E_{CF}=(-0.4n_{t_{2g}}+0.6n_{e_g})\Delta_o.$$` | UNVERIFIED | NOT_CHECKED |
| 188 | `theory/05-coordination-hydration.md` | 11 | `E_{CF}=(-0.4n_{t_{2g}}+0.6n_{e_g})\Delta_o.` | UNVERIFIED | NOT_CHECKED |
| 189 | `theory/05-coordination-hydration.md` | 19 | `$$\Delta G_{Born}=-\frac{N_A z^2e^2}{8\pi\epsilon_0r}(1-\epsilon_r^{-1}).$$` | UNVERIFIED | NOT_CHECKED |
| 190 | `theory/05-coordination-hydration.md` | 19 | `\Delta G_{Born}=-\frac{N_A z^2e^2}{8\pi\epsilon_0r}(1-\epsilon_r^{-1}).` | UNVERIFIED | NOT_CHECKED |
| 191 | `theory/05-coordination-hydration.md` | 25 | `对中性配体 L，$[M(H_2O)_n]^{z+}+L\rightleftharpoons[M(L)(H_2O)_{n-k}]^{z+}+kH_2O$：` | UNVERIFIED | NOT_CHECKED |
| 192 | `theory/05-coordination-hydration.md` | 25 | `[M(H_2O)_n]^{z+}+L\rightleftharpoons[M(L)(H_2O)_{n-k}]^{z+}+kH_2O` | UNVERIFIED | NOT_CHECKED |
| 193 | `theory/05-coordination-hydration.md` | 27 | `$$\Delta G_{sub}=G_{ML,w}+k\mu_w-G_{M,w}-G_L.$$` | UNVERIFIED | NOT_CHECKED |
| 194 | `theory/05-coordination-hydration.md` | 27 | `\Delta G_{sub}=G_{ML,w}+k\mu_w-G_{M,w}-G_L.` | UNVERIFIED | NOT_CHECKED |
| 195 | `theory/05-coordination-hydration.md` | 29 | `水的化学势应对应水相溶剂标准态或明确的其他参考。不同电荷配体需改写质子/离子守恒；不能把脱水代价简单设为 k 倍平均水合能。对 A、B 的同计量置换，$\Delta\Delta G=\Delta G_` | UNVERIFIED | NOT_CHECKED |
| 196 | `theory/05-coordination-hydration.md` | 29 | `\Delta\Delta G=\Delta G_{sub,B}-\Delta G_{sub,A}` | UNVERIFIED | NOT_CHECKED |
| 197 | `theory/05-coordination-hydration.md` | 33 | `在固定几何下定义碎片变形能 $E_{def,L}=E_L(R_{bound})-E_L(R_{free})$，相互作用能 $E_{int}=E_{ML}(R)-E_M(R_M)-E_L(R_L)$，则` | UNVERIFIED | NOT_CHECKED |
| 198 | `theory/05-coordination-hydration.md` | 33 | `E_{def,L}=E_L(R_{bound})-E_L(R_{free})` | UNVERIFIED | NOT_CHECKED |
| 199 | `theory/05-coordination-hydration.md` | 33 | `E_{int}=E_{ML}(R)-E_M(R_M)-E_L(R_L)` | UNVERIFIED | NOT_CHECKED |
| 200 | `theory/05-coordination-hydration.md` | 33 | `\Delta E_{bind}=E_{int}+\sum E_{def}` | UNVERIFIED | NOT_CHECKED |
| 201 | `theory/05-coordination-hydration.md` | 37 | `$$\bar r=\frac{1}{n}\sum_i r_i,\quad \sigma_r=\sqrt{\frac1n\sum_i(r_i-\bar r)^2},\quad \theta_{ij}=\` | UNVERIFIED | NOT_CHECKED |
| 202 | `theory/05-coordination-hydration.md` | 37 | `\bar r=\frac{1}{n}\sum_i r_i,\quad \sigma_r=\sqrt{\frac1n\sum_i(r_i-\bar r)^2},\quad \theta_{ij}=\ar` | UNVERIFIED | NOT_CHECKED |
| 203 | `theory/05-coordination-hydration.md` | 39 | `距离以 Å 表示，角用度或弧度且注明；对不同供体元素分别统计。可计算软配位数 $CN=\sum_i[1+(r_i/r_0)^p]^{-1}$，r0、p 是模型选择并需敏感性分析。与 Shannon 半` | UNVERIFIED | NOT_CHECKED |
| 204 | `theory/05-coordination-hydration.md` | 39 | `CN=\sum_i[1+(r_i/r_0)^p]^{-1}` | UNVERIFIED | NOT_CHECKED |
| 205 | `theory/05-coordination-hydration.md` | 43 | `若游离配体中仅比例 $p_{ready}$ 的构型可结合，且快速平衡、结合态定义清楚，选择该子系综的自由能代价 $\Delta G_{prep}=-RT\ln p_{ready}$。例如 p=0.01` | UNVERIFIED | NOT_CHECKED |
| 206 | `theory/05-coordination-hydration.md` | 43 | `p_{ready}` | UNVERIFIED | NOT_CHECKED |
| 207 | `theory/05-coordination-hydration.md` | 43 | `\Delta G_{prep}=-RT\ln p_{ready}` | UNVERIFIED | NOT_CHECKED |
| 208 | `theory/05-coordination-hydration.md` | 47 | `对 $Ox+ne^-\rightleftharpoons Red$，Nernst 方程 $E=E^\circ-(RT/nF)\ln(a_{Red}/a_{Ox})$；若反应涉及质子、配体或水，则反应商` | UNVERIFIED | NOT_CHECKED |
| 209 | `theory/05-coordination-hydration.md` | 47 | `Ox+ne^-\rightleftharpoons Red` | UNVERIFIED | NOT_CHECKED |
| 210 | `theory/05-coordination-hydration.md` | 47 | `E=E^\circ-(RT/nF)\ln(a_{Red}/a_{Ox})` | UNVERIFIED | NOT_CHECKED |
| 211 | `theory/05-coordination-hydration.md` | 47 | `0.05916/n` | UNVERIFIED | NOT_CHECKED |
| 212 | `theory/06-molecular-properties.md` | 7 | `对 HA 解离 $\Delta G_a^\circ=RT\ln10\,pK_a$。pKa 必须注明溶剂、温度、离子强度及实验/计算来源。辛醇水分配系数：$P=[HA]_{oct}/[HA]_w$（特定` | UNVERIFIED | NOT_CHECKED |
| 213 | `theory/06-molecular-properties.md` | 7 | `\Delta G_a^\circ=RT\ln10\,pK_a` | UNVERIFIED | NOT_CHECKED |
| 214 | `theory/06-molecular-properties.md` | 7 | `P=[HA]_{oct}/[HA]_w` | UNVERIFIED | NOT_CHECKED |
| 215 | `theory/06-molecular-properties.md` | 7 | `\log P=\log_{10}P` | UNVERIFIED | NOT_CHECKED |
| 216 | `theory/06-molecular-properties.md` | 9 | `$$D_{oct/w}=\frac{P}{1+10^{pH-pK_a}},\quad \log D_{oct/w}=\log P-\log_{10}(1+10^{pH-pK_a}).$$` | UNVERIFIED | NOT_CHECKED |
| 217 | `theory/06-molecular-properties.md` | 9 | `D_{oct/w}=\frac{P}{1+10^{pH-pK_a}},\quad \log D_{oct/w}=\log P-\log_{10}(1+10^{pH-pK_a}).` | UNVERIFIED | NOT_CHECKED |
| 218 | `theory/06-molecular-properties.md` | 11 | `这与金属萃取 D 完全不同。单质子碱 B 则在对应近似下 $D=P/(1+10^{pK_a(BH^+)-pH})$。对多元配体、离子对、多相聚集需显式物种模型。` | UNVERIFIED | NOT_CHECKED |
| 219 | `theory/06-molecular-properties.md` | 11 | `D=P/(1+10^{pK_a(BH^+)-pH})` | UNVERIFIED | NOT_CHECKED |
| 220 | `theory/06-molecular-properties.md` | 15 | `$$S_{mol/L}=\frac{S_{g/L}}{M_{g/mol}},\quad \log S=\log_{10}(S_{mol/L}/1\,\mathrm{mol/L}).$$` | UNVERIFIED | NOT_CHECKED |
| 221 | `theory/06-molecular-properties.md` | 15 | `S_{mol/L}=\frac{S_{g/L}}{M_{g/mol}},\quad \log S=\log_{10}(S_{mol/L}/1\,\mathrm{mol/L}).` | UNVERIFIED | NOT_CHECKED |
| 222 | `theory/06-molecular-properties.md` | 17 | `一元酸的理想表观溶解度 $S=S_0(1+10^{pH-pK_a})$（同一中性固相控制、无盐析或其他固相）。碱对应 $S=S_0(1+10^{pK_a-pH})$。对液态萃取剂/混合相不能把该固相公` | UNVERIFIED | NOT_CHECKED |
| 223 | `theory/06-molecular-properties.md` | 17 | `S=S_0(1+10^{pH-pK_a})` | UNVERIFIED | NOT_CHECKED |
| 224 | `theory/06-molecular-properties.md` | 17 | `S=S_0(1+10^{pK_a-pH})` | UNVERIFIED | NOT_CHECKED |
| 225 | `theory/06-molecular-properties.md` | 19 | `若已知自由萃取剂在两相总分析浓度比 $D_L$，无损耗且两相体积比 r，则水相残留比例 $1/(1+rD_L)$。需把化学降解、夹带和机械损耗分开测量。` | UNVERIFIED | NOT_CHECKED |
| 226 | `theory/06-molecular-properties.md` | 19 | `D_L` | UNVERIFIED | NOT_CHECKED |
| 227 | `theory/06-molecular-properties.md` | 19 | `1/(1+rD_L)` | UNVERIFIED | NOT_CHECKED |
| 228 | `theory/06-molecular-properties.md` | 23 | `$$\rho=m/V,\quad \eta=\tau/\dot\gamma,\quad \nu=\eta/\rho.$$` | UNVERIFIED | NOT_CHECKED |
| 229 | `theory/06-molecular-properties.md` | 23 | `\rho=m/V,\quad \eta=\tau/\dot\gamma,\quad \nu=\eta/\rho.` | UNVERIFIED | NOT_CHECKED |
| 230 | `theory/06-molecular-properties.md` | 25 | `动态黏度 η 单位 Pa·s，运动黏度 ν 单位 m²/s；1 mPa·s=1 cP。非牛顿流体需要剪切速率。Stokes–Einstein 模型 $D_{diff}=k_BT/(6\pi\eta r` | UNVERIFIED | NOT_CHECKED |
| 231 | `theory/06-molecular-properties.md` | 25 | `D_{diff}=k_BT/(6\pi\eta r_h)` | UNVERIFIED | NOT_CHECKED |
| 232 | `theory/06-molecular-properties.md` | 29 | `$$\boldsymbol\mu=\sum_iq_i\mathbf r_i,\quad \mu_i^{ind}=\sum_j\alpha_{ij}E_j,\quad \bar\alpha=\mathr` | UNVERIFIED | NOT_CHECKED |
| 233 | `theory/06-molecular-properties.md` | 29 | `\boldsymbol\mu=\sum_iq_i\mathbf r_i,\quad \mu_i^{ind}=\sum_j\alpha_{ij}E_j,\quad \bar\alpha=\mathrm{` | UNVERIFIED | NOT_CHECKED |
| 234 | `theory/06-molecular-properties.md` | 31 | `偶极的点电荷形式为近似；带电体系偶极依赖原点，须统一定义。极化率 SI 与常见 Å³ 极化率体积不同，$\alpha_{vol}=\alpha_{SI}/(4\pi\epsilon_0)$。Claus` | UNVERIFIED | NOT_CHECKED |
| 235 | `theory/06-molecular-properties.md` | 31 | `\alpha_{vol}=\alpha_{SI}/(4\pi\epsilon_0)` | UNVERIFIED | NOT_CHECKED |
| 236 | `theory/06-molecular-properties.md` | 33 | `$$\frac{\epsilon_r-1}{\epsilon_r+2}=\frac{N\alpha_{SI}}{3\epsilon_0}.$$` | UNVERIFIED | NOT_CHECKED |
| 237 | `theory/06-molecular-properties.md` | 33 | `\frac{\epsilon_r-1}{\epsilon_r+2}=\frac{N\alpha_{SI}}{3\epsilon_0}.` | UNVERIFIED | NOT_CHECKED |
| 238 | `theory/06-molecular-properties.md` | 35 | `N 为数密度；永久偶极、关联和离子导电令静态介电响应复杂。不能用单分子偶极直接推断混合萃取相 ε。若无磁且透明频段，$n^2\approx\epsilon_r(\omega)$，非静态值。` | UNVERIFIED | NOT_CHECKED |
| 239 | `theory/06-molecular-properties.md` | 35 | `n^2\approx\epsilon_r(\omega)` | UNVERIFIED | NOT_CHECKED |
| 240 | `theory/06-molecular-properties.md` | 39 | `理想混合体积近似 $V=\sum_i n_i V_i^*$，因此 $\rho=(\sum n_iM_i)/V$。实际偏离用过量摩尔体积 $V^E=V_m-\sum_i x_i V_i^*$。过量 Gi` | UNVERIFIED | NOT_CHECKED |
| 241 | `theory/06-molecular-properties.md` | 39 | `V=\sum_i n_i V_i^*` | UNVERIFIED | NOT_CHECKED |
| 242 | `theory/06-molecular-properties.md` | 39 | `\rho=(\sum n_iM_i)/V` | UNVERIFIED | NOT_CHECKED |
| 243 | `theory/06-molecular-properties.md` | 39 | `V^E=V_m-\sum_i x_i V_i^*` | UNVERIFIED | NOT_CHECKED |
| 244 | `theory/06-molecular-properties.md` | 39 | `RT\ln\gamma_i=\partial(nG^E)/\partial n_i` | UNVERIFIED | NOT_CHECKED |
| 245 | `theory/06-molecular-properties.md` | 43 | `二值指纹 Tanimoto $T=c/(a+b-c)$，a、b 为置位数，c 为公共置位数。必须固定指纹半径、长度、手性及标准化，T 不是物理相互作用强度。供体原子计数不等于可接近供体数；配体质子化状` | UNVERIFIED | NOT_CHECKED |
| 246 | `theory/06-molecular-properties.md` | 43 | `T=c/(a+b-c)` | UNVERIFIED | NOT_CHECKED |
| 247 | `theory/07-quantum-chemistry.md` | 7 | `Born–Oppenheimer 近似下 $\hat H_e\Psi=E_e\Psi$；Kohn–Sham 方程（原子单位）` | UNVERIFIED | NOT_CHECKED |
| 248 | `theory/07-quantum-chemistry.md` | 7 | `\hat H_e\Psi=E_e\Psi` | UNVERIFIED | NOT_CHECKED |
| 249 | `theory/07-quantum-chemistry.md` | 9 | `$$[-\tfrac12\nabla^2+v_{ext}+v_H+v_{xc}]\phi_i=\varepsilon_i\phi_i,\quad \rho(\mathbf r)=\sum_i f_i\` | UNVERIFIED | NOT_CHECKED |
| 250 | `theory/07-quantum-chemistry.md` | 9 | `[-\tfrac12\nabla^2+v_{ext}+v_H+v_{xc}]\phi_i=\varepsilon_i\phi_i,\quad \rho(\mathbf r)=\sum_i f_i\|\` | UNVERIFIED | NOT_CHECKED |
| 251 | `theory/07-quantum-chemistry.md` | 15 | `$$\Delta E=\sum_i\nu_iE_i,\quad G=E_{elec}+E_{ZPE}+\Delta H_{thermal}-TS.$$` | UNVERIFIED | NOT_CHECKED |
| 252 | `theory/07-quantum-chemistry.md` | 15 | `\Delta E=\sum_i\nu_iE_i,\quad G=E_{elec}+E_{ZPE}+\Delta H_{thermal}-TS.` | UNVERIFIED | NOT_CHECKED |
| 253 | `theory/07-quantum-chemistry.md` | 17 | `以软件输出定义为准，避免 ZPE 被加两次。$E_{ZPE}=\frac12\sum_jh\nu_j$（每分子，乘 N_A 转每摩尔）；频率 $\nu_j$ 为 Hz，若使用波数则 $h c\tild` | UNVERIFIED | NOT_CHECKED |
| 254 | `theory/07-quantum-chemistry.md` | 17 | `E_{ZPE}=\frac12\sum_jh\nu_j` | UNVERIFIED | NOT_CHECKED |
| 255 | `theory/07-quantum-chemistry.md` | 17 | `\nu_j` | UNVERIFIED | NOT_CHECKED |
| 256 | `theory/07-quantum-chemistry.md` | 17 | `h c\tilde\nu_j` | UNVERIFIED | NOT_CHECKED |
| 257 | `theory/07-quantum-chemistry.md` | 21 | `$u=h\nu/(k_BT)$，谐振子每摩尔振动熵：` | UNVERIFIED | NOT_CHECKED |
| 258 | `theory/07-quantum-chemistry.md` | 21 | `u=h\nu/(k_BT)` | UNVERIFIED | NOT_CHECKED |
| 259 | `theory/07-quantum-chemistry.md` | 23 | `$$S_{vib}=R\sum_j[u_j/(e^{u_j}-1)-\ln(1-e^{-u_j})].$$` | UNVERIFIED | NOT_CHECKED |
| 260 | `theory/07-quantum-chemistry.md` | 23 | `S_{vib}=R\sum_j[u_j/(e^{u_j}-1)-\ln(1-e^{-u_j})].` | UNVERIFIED | NOT_CHECKED |
| 261 | `theory/07-quantum-chemistry.md` | 29 | `理想气体 $c=p/(RT)$，从 1 atm 到 1 mol/L，每个溶质：` | UNVERIFIED | NOT_CHECKED |
| 262 | `theory/07-quantum-chemistry.md` | 29 | `c=p/(RT)` | UNVERIFIED | NOT_CHECKED |
| 263 | `theory/07-quantum-chemistry.md` | 31 | `$$G^\circ_{1M}-G^\circ_{1atm}=RT\ln(c^\circ RT/p^\circ).$$` | UNVERIFIED | NOT_CHECKED |
| 264 | `theory/07-quantum-chemistry.md` | 31 | `G^\circ_{1M}-G^\circ_{1atm}=RT\ln(c^\circ RT/p^\circ).` | UNVERIFIED | NOT_CHECKED |
| 265 | `theory/07-quantum-chemistry.md` | 33 | `298.15 K、1 atm 时约 +7.93 kJ/mol；反应修正乘 $\Delta\nu=\sum_i\nu_i$，如 A+B→AB 为 −7.93 kJ/mol。若溶剂化模型已经包含转换，则禁` | UNVERIFIED | NOT_CHECKED |
| 266 | `theory/07-quantum-chemistry.md` | 33 | `\Delta\nu=\sum_i\nu_i` | UNVERIFIED | NOT_CHECKED |
| 267 | `theory/07-quantum-chemistry.md` | 37 | `$$G_{ens}=G_{min}-RT\ln\sum_i g_i e^{-(G_i-G_{min})/(RT)},\quad p_i=\frac{g_i e^{-(G_i-G_{min})/(RT)` | UNVERIFIED | NOT_CHECKED |
| 268 | `theory/07-quantum-chemistry.md` | 37 | `G_{ens}=G_{min}-RT\ln\sum_i g_i e^{-(G_i-G_{min})/(RT)},\quad p_i=\frac{g_i e^{-(G_i-G_{min})/(RT)}}` | UNVERIFIED | NOT_CHECKED |
| 269 | `theory/07-quantum-chemistry.md` | 39 | `$g_i$ 是未重复计数的简并度。系综仅能合并相同组成、电荷、参考态且热力学可比较的状态。不同配体数或水合数须经反应循环或固定化学势的半巨正则权重比较。两等能独立构型的自由能比单构型低 $RT\ln2` | UNVERIFIED | NOT_CHECKED |
| 270 | `theory/07-quantum-chemistry.md` | 39 | `g_i` | UNVERIFIED | NOT_CHECKED |
| 271 | `theory/07-quantum-chemistry.md` | 39 | `RT\ln2\approx1.72` | UNVERIFIED | NOT_CHECKED |
| 272 | `theory/07-quantum-chemistry.md` | 39 | `\langle X\rangle=\sum p_iX_i` | UNVERIFIED | NOT_CHECKED |
| 273 | `theory/07-quantum-chemistry.md` | 43 | `Counterpoise 形式 $E_{int}^{CP}=E_{AB}^{AB}-E_A^{AB}-E_B^{AB}$，上标指使用整个复合物基组（ghost），片段保持复合物几何。对金属、不同碎片电` | UNVERIFIED | NOT_CHECKED |
| 274 | `theory/07-quantum-chemistry.md` | 43 | `E_{int}^{CP}=E_{AB}^{AB}-E_A^{AB}-E_B^{AB}` | UNVERIFIED | NOT_CHECKED |
| 275 | `theory/07-quantum-chemistry.md` | 45 | `差分模型误差应按配对反应评估：$\delta_i=\Delta G_i^{high}-\Delta G_i^{low}$，报告平均偏差、分布及方法敏感性。不同方法差值不自动等于概率标准差，尤其不能从同` | UNVERIFIED | NOT_CHECKED |
| 276 | `theory/07-quantum-chemistry.md` | 45 | `\delta_i=\Delta G_i^{high}-\Delta G_i^{low}` | UNVERIFIED | NOT_CHECKED |
| 277 | `theory/07-quantum-chemistry.md` | 49 | `区分标量相对论与自旋轨道耦合；4f-in-core ECP 不能用于直接解释被冻结的 4f 电子性质。开放壳层比较可行多重度及几何；$\langle S^2\rangle$ 只是诊断之一，不能自动选择` | UNVERIFIED | NOT_CHECKED |
| 278 | `theory/07-quantum-chemistry.md` | 49 | `\langle S^2\rangle` | UNVERIFIED | NOT_CHECKED |
| 279 | `theory/08-statistical-mechanics-md.md` | 7 | `NVT 正则系综 $Z=\sum_s e^{-\beta E_s}$，$A=-k_BT\ln Z$，$\beta=1/(k_BT)$。NPT 对应 Gibbs 自由能及等温等压配分函数；不能任意混用 ` | UNVERIFIED | NOT_CHECKED |
| 280 | `theory/08-statistical-mechanics-md.md` | 7 | `Z=\sum_s e^{-\beta E_s}` | UNVERIFIED | NOT_CHECKED |
| 281 | `theory/08-statistical-mechanics-md.md` | 7 | `A=-k_BT\ln Z` | UNVERIFIED | NOT_CHECKED |
| 282 | `theory/08-statistical-mechanics-md.md` | 7 | `\beta=1/(k_BT)` | UNVERIFIED | NOT_CHECKED |
| 283 | `theory/08-statistical-mechanics-md.md` | 7 | `\langle X\rangle=\sum_s p_sX_s` | UNVERIFIED | NOT_CHECKED |
| 284 | `theory/08-statistical-mechanics-md.md` | 11 | `$$m_i\ddot{\mathbf r}_i=-\nabla_iU,\quad U=U_{bond}+U_{angle}+U_{torsion}+U_{nb}.$$` | UNVERIFIED | NOT_CHECKED |
| 285 | `theory/08-statistical-mechanics-md.md` | 11 | `m_i\ddot{\mathbf r}_i=-\nabla_iU,\quad U=U_{bond}+U_{angle}+U_{torsion}+U_{nb}.` | UNVERIFIED | NOT_CHECKED |
| 286 | `theory/08-statistical-mechanics-md.md` | 13 | `常见非键项 $4\epsilon[(\sigma/r)^{12}-(\sigma/r)^6]+q_iq_j/(4\pi\epsilon_0r)$。多价金属力场可能过度或不足结合；非极化固定电荷模型不一` | UNVERIFIED | NOT_CHECKED |
| 287 | `theory/08-statistical-mechanics-md.md` | 13 | `4\epsilon[(\sigma/r)^{12}-(\sigma/r)^6]+q_iq_j/(4\pi\epsilon_0r)` | UNVERIFIED | NOT_CHECKED |
| 288 | `theory/08-statistical-mechanics-md.md` | 17 | `$$g_{AB}(r)=\rho_B(r)/\rho_B^{bulk},\quad CN_{AB}(r_c)=4\pi\rho_B\int_0^{r_c}g_{AB}(r)r^2dr.$$` | UNVERIFIED | NOT_CHECKED |
| 289 | `theory/08-statistical-mechanics-md.md` | 17 | `g_{AB}(r)=\rho_B(r)/\rho_B^{bulk},\quad CN_{AB}(r_c)=4\pi\rho_B\int_0^{r_c}g_{AB}(r)r^2dr.` | UNVERIFIED | NOT_CHECKED |
| 290 | `theory/08-statistical-mechanics-md.md` | 21 | `$$D_{diff}=\lim_{t\to\infty}\frac{\langle\|\mathbf r(t)-\mathbf r(0)\|^2\rangle}{6t}.$$` | UNVERIFIED | NOT_CHECKED |
| 291 | `theory/08-statistical-mechanics-md.md` | 21 | `D_{diff}=\lim_{t\to\infty}\frac{\langle\|\mathbf r(t)-\mathbf r(0)\|^2\rangle}{6t}.` | UNVERIFIED | NOT_CHECKED |
| 292 | `theory/08-statistical-mechanics-md.md` | 27 | `$$F(q)=-k_BT\ln P(q)+C.$$` | UNVERIFIED | NOT_CHECKED |
| 293 | `theory/08-statistical-mechanics-md.md` | 27 | `F(q)=-k_BT\ln P(q)+C.` | UNVERIFIED | NOT_CHECKED |
| 294 | `theory/08-statistical-mechanics-md.md` | 29 | `概率密度依赖坐标度量与 Jacobian；对于均匀稀溶液的径向对关联，$w(r)=-k_BT\ln g(r)+C$，不能直接用未校正的径向直方图等同。Umbrella 偏置 $U_i(q)=\tfra` | UNVERIFIED | NOT_CHECKED |
| 295 | `theory/08-statistical-mechanics-md.md` | 29 | `w(r)=-k_BT\ln g(r)+C` | UNVERIFIED | NOT_CHECKED |
| 296 | `theory/08-statistical-mechanics-md.md` | 29 | `U_i(q)=\tfrac12k_i(q-q_i)^2` | UNVERIFIED | NOT_CHECKED |
| 297 | `theory/08-statistical-mechanics-md.md` | 35 | `$$\Delta F_{A\to B}=-k_BT\ln\langle e^{-\beta(U_B-U_A)}\rangle_A.$$` | UNVERIFIED | NOT_CHECKED |
| 298 | `theory/08-statistical-mechanics-md.md` | 35 | `\Delta F_{A\to B}=-k_BT\ln\langle e^{-\beta(U_B-U_A)}\rangle_A.` | UNVERIFIED | NOT_CHECKED |
| 299 | `theory/08-statistical-mechanics-md.md` | 37 | `热力学积分 $\Delta F=\int_0^1\langle\partial U/\partial\lambda\rangle_\lambda d\lambda$（NVT；NPT 对应 G）。实际常` | UNVERIFIED | NOT_CHECKED |
| 300 | `theory/08-statistical-mechanics-md.md` | 37 | `\Delta F=\int_0^1\langle\partial U/\partial\lambda\rangle_\lambda d\lambda` | UNVERIFIED | NOT_CHECKED |
| 301 | `theory/08-statistical-mechanics-md.md` | 43 | `$$\gamma=\frac{L_z}{2}\left[P_{zz}-\frac{P_{xx}+P_{yy}}2\right].$$` | UNVERIFIED | NOT_CHECKED |
| 302 | `theory/08-statistical-mechanics-md.md` | 43 | `\gamma=\frac{L_z}{2}\left[P_{zz}-\frac{P_{xx}+P_{yy}}2\right].` | UNVERIFIED | NOT_CHECKED |
| 303 | `theory/08-statistical-mechanics-md.md` | 49 | `对均匀时间序列，$g=1+2\sum_{k\ge1}\rho_k$（实际截断需说明），$N_{eff}\approx N/g$。$SE\approx s/\sqrt{N_{eff}}$。不可把每个 M` | UNVERIFIED | NOT_CHECKED |
| 304 | `theory/08-statistical-mechanics-md.md` | 49 | `g=1+2\sum_{k\ge1}\rho_k` | UNVERIFIED | NOT_CHECKED |
| 305 | `theory/08-statistical-mechanics-md.md` | 49 | `N_{eff}\approx N/g` | UNVERIFIED | NOT_CHECKED |
| 306 | `theory/08-statistical-mechanics-md.md` | 49 | `SE\approx s/\sqrt{N_{eff}}` | UNVERIFIED | NOT_CHECKED |
| 307 | `theory/09-kinetics-transport.md` | 7 | `一阶可逆模型 $A\rightleftharpoons B$，$d[B]/dt=k_f[A]-k_b[B]$；若总量固定且同相同计量，$K_c=k_f/k_b$，松弛时间 $\tau=(k_f+k_b` | UNVERIFIED | NOT_CHECKED |
| 308 | `theory/09-kinetics-transport.md` | 7 | `A\rightleftharpoons B` | UNVERIFIED | NOT_CHECKED |
| 309 | `theory/09-kinetics-transport.md` | 7 | `d[B]/dt=k_f[A]-k_b[B]` | UNVERIFIED | NOT_CHECKED |
| 310 | `theory/09-kinetics-transport.md` | 7 | `K_c=k_f/k_b` | UNVERIFIED | NOT_CHECKED |
| 311 | `theory/09-kinetics-transport.md` | 7 | `\tau=(k_f+k_b)^{-1}` | UNVERIFIED | NOT_CHECKED |
| 312 | `theory/09-kinetics-transport.md` | 11 | `$$k=A\exp(-E_a/RT),\quad \ln(k_2/k_1)=-\frac{E_a}{R}(1/T_2-1/T_1).$$` | UNVERIFIED | NOT_CHECKED |
| 313 | `theory/09-kinetics-transport.md` | 11 | `k=A\exp(-E_a/RT),\quad \ln(k_2/k_1)=-\frac{E_a}{R}(1/T_2-1/T_1).` | UNVERIFIED | NOT_CHECKED |
| 314 | `theory/09-kinetics-transport.md` | 15 | `$$k=\kappa\frac{k_BT}{h}\exp(-\Delta G^\ddagger/RT).$$` | UNVERIFIED | NOT_CHECKED |
| 315 | `theory/09-kinetics-transport.md` | 15 | `k=\kappa\frac{k_BT}{h}\exp(-\Delta G^\ddagger/RT).` | UNVERIFIED | NOT_CHECKED |
| 316 | `theory/09-kinetics-transport.md` | 21 | `Fick 定律 $\mathbf J=-D_{diff}\nabla c$，J 为 mol m⁻² s⁻¹；恒定扩散系数且无对流/反应时 $\partial c/\partial t=D_{diff}` | UNVERIFIED | NOT_CHECKED |
| 317 | `theory/09-kinetics-transport.md` | 21 | `\mathbf J=-D_{diff}\nabla c` | UNVERIFIED | NOT_CHECKED |
| 318 | `theory/09-kinetics-transport.md` | 21 | `\partial c/\partial t=D_{diff}\nabla^2c` | UNVERIFIED | NOT_CHECKED |
| 319 | `theory/09-kinetics-transport.md` | 21 | `t_D\sim L^2/D_{diff}` | UNVERIFIED | NOT_CHECKED |
| 320 | `theory/09-kinetics-transport.md` | 23 | `双膜模型假定界面瞬时局部平衡 $C_{o,i}=D_M C_{a,i}$、线性浓度驱动力、固定 D：` | UNVERIFIED | NOT_CHECKED |
| 321 | `theory/09-kinetics-transport.md` | 23 | `C_{o,i}=D_M C_{a,i}` | UNVERIFIED | NOT_CHECKED |
| 322 | `theory/09-kinetics-transport.md` | 25 | `$$J=k_a(C_{a,b}-C_{a,i})=k_o(C_{o,i}-C_{o,b})=K_a(C_{a,b}-C_{o,b}/D_M),$$` | UNVERIFIED | NOT_CHECKED |
| 323 | `theory/09-kinetics-transport.md` | 25 | `J=k_a(C_{a,b}-C_{a,i})=k_o(C_{o,i}-C_{o,b})=K_a(C_{a,b}-C_{o,b}/D_M),` | UNVERIFIED | NOT_CHECKED |
| 324 | `theory/09-kinetics-transport.md` | 27 | `$$1/K_a=1/k_a+1/(D_M k_o).$$` | UNVERIFIED | NOT_CHECKED |
| 325 | `theory/09-kinetics-transport.md` | 27 | `1/K_a=1/k_a+1/(D_M k_o).` | UNVERIFIED | NOT_CHECKED |
| 326 | `theory/09-kinetics-transport.md` | 33 | `固定相体积及界面面积 A，$V_a\dot C_a=-AJ$，$V_o\dot C_o=AJ$，得` | UNVERIFIED | NOT_CHECKED |
| 327 | `theory/09-kinetics-transport.md` | 33 | `V_a\dot C_a=-AJ` | UNVERIFIED | NOT_CHECKED |
| 328 | `theory/09-kinetics-transport.md` | 33 | `V_o\dot C_o=AJ` | UNVERIFIED | NOT_CHECKED |
| 329 | `theory/09-kinetics-transport.md` | 35 | `$$C_a(t)-C_{a,eq}=(C_a(0)-C_{a,eq})e^{-t/\tau},\quad \tau^{-1}=AK_a(1/V_a+1/(D_MV_o)).$$` | UNVERIFIED | NOT_CHECKED |
| 330 | `theory/09-kinetics-transport.md` | 35 | `C_a(t)-C_{a,eq}=(C_a(0)-C_{a,eq})e^{-t/\tau},\quad \tau^{-1}=AK_a(1/V_a+1/(D_MV_o)).` | UNVERIFIED | NOT_CHECKED |
| 331 | `theory/09-kinetics-transport.md` | 37 | `若最初有机相为空且模型适用，$e(t)=e_{eq}(1-e^{-t/\tau})$。t=3τ 时约达到平衡转移量的95%，不是所有实验的固定平衡时间。搅拌改变面积及传质系数；用时间曲线、转速、相比例` | UNVERIFIED | NOT_CHECKED |
| 332 | `theory/09-kinetics-transport.md` | 37 | `e(t)=e_{eq}(1-e^{-t/\tau})` | UNVERIFIED | NOT_CHECKED |
| 333 | `theory/09-kinetics-transport.md` | 41 | `$$Re=\rho UL/\eta,\quad Sc=\eta/(\rho D_{diff}),\quad Sh=kL/D_{diff},\quad Da=k_{rxn}L^2/D_{diff}.$$` | UNVERIFIED | NOT_CHECKED |
| 334 | `theory/09-kinetics-transport.md` | 41 | `Re=\rho UL/\eta,\quad Sc=\eta/(\rho D_{diff}),\quad Sh=kL/D_{diff},\quad Da=k_{rxn}L^2/D_{diff}.` | UNVERIFIED | NOT_CHECKED |
| 335 | `theory/10-process.md` | 7 | `设水相载体流量 F、有机载体流量 S（同一摩尔/质量或体积基准），稀溶质线性平衡 $y=Kx$，x、y 为与流量基准一致的溶质浓度或比值。萃取因子 $\mathcal E=KS/F$。N 个理想平衡级` | UNVERIFIED | NOT_CHECKED |
| 336 | `theory/10-process.md` | 7 | `y=Kx` | UNVERIFIED | NOT_CHECKED |
| 337 | `theory/10-process.md` | 7 | `\mathcal E=KS/F` | UNVERIFIED | NOT_CHECKED |
| 338 | `theory/10-process.md` | 9 | `$$\frac{x_{out}}{x_{in}}=\frac{1}{1+\mathcal E+\cdots+\mathcal E^N}=\frac{\mathcal E-1}{\mathcal E^{` | UNVERIFIED | NOT_CHECKED |
| 339 | `theory/10-process.md` | 9 | `\frac{x_{out}}{x_{in}}=\frac{1}{1+\mathcal E+\cdots+\mathcal E^N}=\frac{\mathcal E-1}{\mathcal E^{N+` | UNVERIFIED | NOT_CHECKED |
| 340 | `theory/10-process.md` | 11 | `$\mathcal E=1$ 时极限 $1/(N+1)$。与错流公式不同；高负载、酸耗、非线性等温线、相体积变化需逐级数值求解。` | UNVERIFIED | NOT_CHECKED |
| 341 | `theory/10-process.md` | 11 | `\mathcal E=1` | UNVERIFIED | NOT_CHECKED |
| 342 | `theory/10-process.md` | 11 | `1/(N+1)` | UNVERIFIED | NOT_CHECKED |
| 343 | `theory/10-process.md` | 13 | `导出方式：第 j 级守恒 $F x_{j-1}+S y_{j+1}=F x_j+S y_j$，$y_j=K x_j$，边界 $x_0=x_{in}, y_{N+1}=0$；相邻浓度差构成几何序列。` | UNVERIFIED | NOT_CHECKED |
| 344 | `theory/10-process.md` | 13 | `F x_{j-1}+S y_{j+1}=F x_j+S y_j` | UNVERIFIED | NOT_CHECKED |
| 345 | `theory/10-process.md` | 13 | `y_j=K x_j` | UNVERIFIED | NOT_CHECKED |
| 346 | `theory/10-process.md` | 13 | `x_0=x_{in}, y_{N+1}=0` | UNVERIFIED | NOT_CHECKED |
| 347 | `theory/10-process.md` | 17 | `初始金属在有机相，反萃条件下 $D_{strip}=C_o/C_a$，$r=V_o/V_a$，则水相反萃分数 $e_{strip}=1/(1+D_{strip}r)$。独立后续步骤、无再循环时 $R_` | UNVERIFIED | NOT_CHECKED |
| 348 | `theory/10-process.md` | 17 | `D_{strip}=C_o/C_a` | UNVERIFIED | NOT_CHECKED |
| 349 | `theory/10-process.md` | 17 | `r=V_o/V_a` | UNVERIFIED | NOT_CHECKED |
| 350 | `theory/10-process.md` | 17 | `e_{strip}=1/(1+D_{strip}r)` | UNVERIFIED | NOT_CHECKED |
| 351 | `theory/10-process.md` | 17 | `R_{total}=e_{extract}e_{scrub,retained}e_{strip}e_{recovery}` | UNVERIFIED | NOT_CHECKED |
| 352 | `theory/10-process.md` | 19 | `单位金属萃取剂净耗 $m_{loss}/m_{product}$；理论酸耗与质子计量相关 $n_{H^+}=\nu_H n_M$（按反应方向区分产酸、耗酸），实际还含中和及副反应。高 D 但 D_st` | UNVERIFIED | NOT_CHECKED |
| 353 | `theory/10-process.md` | 19 | `m_{loss}/m_{product}` | UNVERIFIED | NOT_CHECKED |
| 354 | `theory/10-process.md` | 19 | `n_{H^+}=\nu_H n_M` | UNVERIFIED | NOT_CHECKED |
| 355 | `theory/10-process.md` | 23 | `实验负载量 $q=n_{M,o}/V_o$（mol/L）或 $n_M/n_L$（无量纲），不得混用。Langmuir 型经验式 $q=q_{max}Kc/(1+Kc)$ 只在定义的位点和条件下适用，液` | UNVERIFIED | NOT_CHECKED |
| 356 | `theory/10-process.md` | 23 | `q=n_{M,o}/V_o` | UNVERIFIED | NOT_CHECKED |
| 357 | `theory/10-process.md` | 23 | `n_M/n_L` | UNVERIFIED | NOT_CHECKED |
| 358 | `theory/10-process.md` | 23 | `q=q_{max}Kc/(1+Kc)` | UNVERIFIED | NOT_CHECKED |
| 359 | `theory/10-process.md` | 23 | `q_i=q_{max}K_i c_i/(1+\sum_jK_jc_j)` | UNVERIFIED | NOT_CHECKED |
| 360 | `theory/10-process.md` | 27 | `$$G_{mix}=RT\sum_i n_i\ln x_i+nG^E.$$` | UNVERIFIED | NOT_CHECKED |
| 361 | `theory/10-process.md` | 27 | `G_{mix}=RT\sum_i n_i\ln x_i+nG^E.` | UNVERIFIED | NOT_CHECKED |
| 362 | `theory/10-process.md` | 29 | `二元体系摩尔混合自由能 $g(x)$，局部稳定要求 $g''(x)>0$；$g''=0$ 为旋节线（spinodal）边界，$g''<0$ 时对小涨落不稳定。两相共存需共同切线（两组分化学势同时相等）` | UNVERIFIED | NOT_CHECKED |
| 363 | `theory/10-process.md` | 29 | `g(x)` | UNVERIFIED | NOT_CHECKED |
| 364 | `theory/10-process.md` | 29 | `g''(x)>0` | UNVERIFIED | NOT_CHECKED |
| 365 | `theory/10-process.md` | 29 | `g''=0` | UNVERIFIED | NOT_CHECKED |
| 366 | `theory/10-process.md` | 29 | `g''<0` | UNVERIFIED | NOT_CHECKED |
| 367 | `theory/10-process.md` | 29 | `g/RT=x\ln x+(1-x)\ln(1-x)+\chi x(1-x)` | UNVERIFIED | NOT_CHECKED |
| 368 | `theory/10-process.md` | 29 | `1/x+1/(1-x)-2\chi` | UNVERIFIED | NOT_CHECKED |
| 369 | `theory/10-process.md` | 33 | `质量强度 $PMI=m_{inputs}/m_{product}$，E-factor $=m_{waste}/m_{product}$；仅当边界一致、所有输入计入且除产品外全为废物时 PMI=E-fa` | UNVERIFIED | NOT_CHECKED |
| 370 | `theory/10-process.md` | 33 | `PMI=m_{inputs}/m_{product}` | UNVERIFIED | NOT_CHECKED |
| 371 | `theory/10-process.md` | 33 | `=m_{waste}/m_{product}` | UNVERIFIED | NOT_CHECKED |
| 372 | `theory/10-process.md` | 33 | `\sum_j W_j/m_{product}` | UNVERIFIED | NOT_CHECKED |
| 373 | `theory/10-process.md` | 33 | `\sum c_im_i/m_{product}` | UNVERIFIED | NOT_CHECKED |
| 374 | `theory/11-statistics-uncertainty.md` | 7 | `若 $y=f(\mathbf x)$，小误差近似 $\mathrm{Var}(y)\approx\nabla f^T\Sigma\nabla f$。特别是 $D=C_o/C_a$：` | UNVERIFIED | NOT_CHECKED |
| 375 | `theory/11-statistics-uncertainty.md` | 7 | `y=f(\mathbf x)` | UNVERIFIED | NOT_CHECKED |
| 376 | `theory/11-statistics-uncertainty.md` | 7 | `\mathrm{Var}(y)\approx\nabla f^T\Sigma\nabla f` | UNVERIFIED | NOT_CHECKED |
| 377 | `theory/11-statistics-uncertainty.md` | 7 | `D=C_o/C_a` | UNVERIFIED | NOT_CHECKED |
| 378 | `theory/11-statistics-uncertainty.md` | 9 | `$$\mathrm{Var}(\log_{10}D)\approx\frac1{(\ln10)^2}\left[\frac{\sigma_o^2}{C_o^2}+\frac{\sigma_a^2}{C` | UNVERIFIED | NOT_CHECKED |
| 379 | `theory/11-statistics-uncertainty.md` | 9 | `\mathrm{Var}(\log_{10}D)\approx\frac1{(\ln10)^2}\left[\frac{\sigma_o^2}{C_o^2}+\frac{\sigma_a^2}{C_a` | UNVERIFIED | NOT_CHECKED |
| 380 | `theory/11-statistics-uncertainty.md` | 15 | `令 $x_A=\log D_A,x_B=\log D_B$，$s=x_A-x_B$：` | UNVERIFIED | NOT_CHECKED |
| 381 | `theory/11-statistics-uncertainty.md` | 15 | `x_A=\log D_A,x_B=\log D_B` | UNVERIFIED | NOT_CHECKED |
| 382 | `theory/11-statistics-uncertainty.md` | 15 | `s=x_A-x_B` | UNVERIFIED | NOT_CHECKED |
| 383 | `theory/11-statistics-uncertainty.md` | 17 | `$$\sigma_s^2=\sigma_A^2+\sigma_B^2-2\mathrm{Cov}(x_A,x_B).$$` | UNVERIFIED | NOT_CHECKED |
| 384 | `theory/11-statistics-uncertainty.md` | 17 | `\sigma_s^2=\sigma_A^2+\sigma_B^2-2\mathrm{Cov}(x_A,x_B).` | UNVERIFIED | NOT_CHECKED |
| 385 | `theory/11-statistics-uncertainty.md` | 19 | `共同实验误差可能部分抵消，也可能增加。示例 σ_A=σ_B=0.2，相关系数0.5 时 σ_s=0.2；独立时约0.283。对应自由能误差在简化交换模型下为 $RT\ln10\,\sigma_s$。配` | UNVERIFIED | NOT_CHECKED |
| 386 | `theory/11-statistics-uncertainty.md` | 19 | `RT\ln10\,\sigma_s` | UNVERIFIED | NOT_CHECKED |
| 387 | `theory/11-statistics-uncertainty.md` | 23 | `独立同分布重复的样本均值 $\bar x=n^{-1}\sum x_i$，$s^2=\sum(x_i-\bar x)^2/(n-1)$，$SE=s/\sqrt n$；正态近似或正态独立条件下的 t 区` | UNVERIFIED | NOT_CHECKED |
| 388 | `theory/11-statistics-uncertainty.md` | 23 | `\bar x=n^{-1}\sum x_i` | UNVERIFIED | NOT_CHECKED |
| 389 | `theory/11-statistics-uncertainty.md` | 23 | `s^2=\sum(x_i-\bar x)^2/(n-1)` | UNVERIFIED | NOT_CHECKED |
| 390 | `theory/11-statistics-uncertainty.md` | 23 | `SE=s/\sqrt n` | UNVERIFIED | NOT_CHECKED |
| 391 | `theory/11-statistics-uncertainty.md` | 23 | `\bar x\pm t_{1-\alpha/2,n-1}SE` | UNVERIFIED | NOT_CHECKED |
| 392 | `theory/11-statistics-uncertainty.md` | 27 | `若 $C_a<L_a$、$C_o$ 已测，则 $D>C_o/L_a$（忽略 C_o 误差时），是下界，不是精确值。若 $C_o<L_o$，则 D 有上界。对选择性区间 $x_A\in[l_A,u_A]` | UNVERIFIED | NOT_CHECKED |
| 393 | `theory/11-statistics-uncertainty.md` | 27 | `C_a<L_a` | UNVERIFIED | NOT_CHECKED |
| 394 | `theory/11-statistics-uncertainty.md` | 27 | `C_o` | UNVERIFIED | NOT_CHECKED |
| 395 | `theory/11-statistics-uncertainty.md` | 27 | `D>C_o/L_a` | UNVERIFIED | NOT_CHECKED |
| 396 | `theory/11-statistics-uncertainty.md` | 27 | `C_o<L_o` | UNVERIFIED | NOT_CHECKED |
| 397 | `theory/11-statistics-uncertainty.md` | 27 | `x_A\in[l_A,u_A],x_B\in[l_B,u_B]` | UNVERIFIED | NOT_CHECKED |
| 398 | `theory/11-statistics-uncertainty.md` | 27 | `s\in[l_A-u_B,u_A-l_B]` | UNVERIFIED | NOT_CHECKED |
| 399 | `theory/11-statistics-uncertainty.md` | 31 | `$$MAE=\frac1n\sum\|y_i-\hat y_i\|,\quad RMSE=\sqrt{\frac1n\sum(y_i-\hat y_i)^2},\quad R^2=1-\frac{\s` | UNVERIFIED | NOT_CHECKED |
| 400 | `theory/11-statistics-uncertainty.md` | 31 | `MAE=\frac1n\sum\|y_i-\hat y_i\|,\quad RMSE=\sqrt{\frac1n\sum(y_i-\hat y_i)^2},\quad R^2=1-\frac{\sum` | UNVERIFIED | NOT_CHECKED |
| 401 | `theory/11-statistics-uncertainty.md` | 37 | `Kendall τ_b：$\tau_b=(C-D)/\sqrt{(C+D+T_x)(C+D+T_y)}$，C/D 为一致/反向对数，T_x/T_y 为仅一侧并列的对数；两侧均并列不计。分母为0时未定义` | UNVERIFIED | NOT_CHECKED |
| 402 | `theory/11-statistics-uncertainty.md` | 37 | `\tau_b=(C-D)/\sqrt{(C+D+T_x)(C+D+T_y)}` | UNVERIFIED | NOT_CHECKED |
| 403 | `theory/11-statistics-uncertainty.md` | 37 | `=\|S_k^{pred}\cap S_k^{true}\|/k` | UNVERIFIED | NOT_CHECKED |
| 404 | `theory/11-statistics-uncertainty.md` | 39 | `选单一候选的 regret（越大越好指标）$r=\max_{i\in P}y_i-y_{\hat i}$；Top-k best-found regret $=\max_{P}y-\max_{S_k^{` | UNVERIFIED | NOT_CHECKED |
| 405 | `theory/11-statistics-uncertainty.md` | 39 | `r=\max_{i\in P}y_i-y_{\hat i}` | UNVERIFIED | NOT_CHECKED |
| 406 | `theory/11-statistics-uncertainty.md` | 39 | `=\max_{P}y-\max_{S_k^{pred}}y` | UNVERIFIED | NOT_CHECKED |
| 407 | `theory/11-statistics-uncertainty.md` | 43 | `Split conformal：训练集拟合模型，独立校准集残差 $r_i=\|y_i-\hat y_i\|$，取第 $\lceil(n_{cal}+1)(1-\alpha)\rceil$ 小的残差 q` | UNVERIFIED | NOT_CHECKED |
| 408 | `theory/11-statistics-uncertainty.md` | 43 | `r_i=\|y_i-\hat y_i\|` | UNVERIFIED | NOT_CHECKED |
| 409 | `theory/11-statistics-uncertainty.md` | 43 | `\lceil(n_{cal}+1)(1-\alpha)\rceil` | UNVERIFIED | NOT_CHECKED |
| 410 | `theory/11-statistics-uncertainty.md` | 43 | `[\hat y-q,\hat y+q]` | UNVERIFIED | NOT_CHECKED |
| 411 | `theory/11-statistics-uncertainty.md` | 43 | `n^{-1}\sum\mathbf1(y_i\in I_i)` | UNVERIFIED | NOT_CHECKED |
| 412 | `theory/12-screening-active-learning.md` | 7 | `同条件下 $s_{AB}=y_A-y_B$，$s_{BA}=-s_{AB}$，$s_{AB}+s_{BC}=s_{AC}$；这里 y=logD，循环恒等式必须对应相同竞争实验条件。直接预测 s 的模型` | UNVERIFIED | NOT_CHECKED |
| 413 | `theory/12-screening-active-learning.md` | 7 | `s_{AB}=y_A-y_B` | UNVERIFIED | NOT_CHECKED |
| 414 | `theory/12-screening-active-learning.md` | 7 | `s_{BA}=-s_{AB}` | UNVERIFIED | NOT_CHECKED |
| 415 | `theory/12-screening-active-learning.md` | 7 | `s_{AB}+s_{BC}=s_{AC}` | UNVERIFIED | NOT_CHECKED |
| 416 | `theory/12-screening-active-learning.md` | 7 | `f(A,B)-f(B,A)` | UNVERIFIED | NOT_CHECKED |
| 417 | `theory/12-screening-active-learning.md` | 9 | `设计层级：条件模型 $y=f(metal,ligand,condition)$，再预测配对；物理模型 $y=y_{phys}+\delta_{ML}$；物理模型仅在独立证据或训练内拟合下使用。拟合斜率` | UNVERIFIED | NOT_CHECKED |
| 418 | `theory/12-screening-active-learning.md` | 9 | `y=f(metal,ligand,condition)` | UNVERIFIED | NOT_CHECKED |
| 419 | `theory/12-screening-active-learning.md` | 9 | `y=y_{phys}+\delta_{ML}` | UNVERIFIED | NOT_CHECKED |
| 420 | `theory/12-screening-active-learning.md` | 9 | `y=b+\nu_H pH+n\log a_L` | UNVERIFIED | NOT_CHECKED |
| 421 | `theory/12-screening-active-learning.md` | 13 | `示例 Ridge：$\min_w\sum_i(y_i-x_i^Tw)^2+\lambda\\|w\\|_2^2$，特征缩放与 λ 在训练内确定。若有测量方差可用 $\sum_i(y_i-\hat y_` | UNVERIFIED | NOT_CHECKED |
| 422 | `theory/12-screening-active-learning.md` | 13 | `\min_w\sum_i(y_i-x_i^Tw)^2+\lambda\\|w\\|_2^2` | UNVERIFIED | NOT_CHECKED |
| 423 | `theory/12-screening-active-learning.md` | 13 | `\sum_i(y_i-\hat y_i)^2/\sigma_i^2` | UNVERIFIED | NOT_CHECKED |
| 424 | `theory/12-screening-active-learning.md` | 13 | `y_{ij}=f(x_{ij})+b_j+\epsilon_{ij}` | UNVERIFIED | NOT_CHECKED |
| 425 | `theory/12-screening-active-learning.md` | 17 | `假设零均值 GP，核矩阵 K 与独立观测噪声 $\sigma_n^2I$，预测潜函数：` | UNVERIFIED | NOT_CHECKED |
| 426 | `theory/12-screening-active-learning.md` | 17 | `\sigma_n^2I` | UNVERIFIED | NOT_CHECKED |
| 427 | `theory/12-screening-active-learning.md` | 19 | `$$\mu_*=k_*^T(K+\sigma_n^2I)^{-1}y,\quad v_*=k_{**}-k_*^T(K+\sigma_n^2I)^{-1}k_*.$$` | UNVERIFIED | NOT_CHECKED |
| 428 | `theory/12-screening-active-learning.md` | 19 | `\mu_*=k_*^T(K+\sigma_n^2I)^{-1}y,\quad v_*=k_{**}-k_*^T(K+\sigma_n^2I)^{-1}k_*.` | UNVERIFIED | NOT_CHECKED |
| 429 | `theory/12-screening-active-learning.md` | 21 | `预测新观测还需加观测噪声；实际用 Cholesky 求解避免显式逆。RBF 核 $k(x,x')=\sigma_f^2\exp[-\\|x-x'\\|^2/(2\ell^2)]$，结构指纹可用适配的 ` | UNVERIFIED | NOT_CHECKED |
| 430 | `theory/12-screening-active-learning.md` | 21 | `k(x,x')=\sigma_f^2\exp[-\\|x-x'\\|^2/(2\ell^2)]` | UNVERIFIED | NOT_CHECKED |
| 431 | `theory/12-screening-active-learning.md` | 25 | `最大化任务：UCB $a(x)=\mu(x)+\kappa\sigma(x)$。Expected improvement 对高斯预测：` | UNVERIFIED | NOT_CHECKED |
| 432 | `theory/12-screening-active-learning.md` | 25 | `a(x)=\mu(x)+\kappa\sigma(x)` | UNVERIFIED | NOT_CHECKED |
| 433 | `theory/12-screening-active-learning.md` | 27 | `$$EI=(\mu-f_{best}-\xi)\Phi(z)+\sigma\phi(z),\quad z=(\mu-f_{best}-\xi)/\sigma.$$` | UNVERIFIED | NOT_CHECKED |
| 434 | `theory/12-screening-active-learning.md` | 27 | `EI=(\mu-f_{best}-\xi)\Phi(z)+\sigma\phi(z),\quad z=(\mu-f_{best}-\xi)/\sigma.` | UNVERIFIED | NOT_CHECKED |
| 435 | `theory/12-screening-active-learning.md` | 29 | `$\sigma>0$ 时成立；为零时取 $\max(\mu-f_{best}-\xi,0)$。Φ/φ 为标准正态 CDF/PDF；噪声标签的 f_best 选择需审计。可探索 $EI/cost$，但不` | UNVERIFIED | NOT_CHECKED |
| 436 | `theory/12-screening-active-learning.md` | 29 | `\sigma>0` | UNVERIFIED | NOT_CHECKED |
| 437 | `theory/12-screening-active-learning.md` | 29 | `\max(\mu-f_{best}-\xi,0)` | UNVERIFIED | NOT_CHECKED |
| 438 | `theory/12-screening-active-learning.md` | 29 | `EI/cost` | UNVERIFIED | NOT_CHECKED |
| 439 | `theory/12-screening-active-learning.md` | 33 | `若所有指标已变换为越大越好，候选 x 支配 y 当且仅当所有 $f_j(x)\ge f_j(y)$ 且至少一项严格更大。Pareto 集无内部支配，但依赖候选池与不确定性。不要将缺失反萃/毒性指标设为` | UNVERIFIED | NOT_CHECKED |
| 440 | `theory/12-screening-active-learning.md` | 33 | `f_j(x)\ge f_j(y)` | UNVERIFIED | NOT_CHECKED |
| 441 | `theory/12-screening-active-learning.md` | 33 | `D_A\ge D_{min},D_{strip}\le D_{max}` | UNVERIFIED | NOT_CHECKED |
| 442 | `theory/12-screening-active-learning.md` | 35 | `若预测 s 正态、阈值 s0，则 $P(s\ge s_0)=1-\Phi((s_0-\mu_s)/\sigma_s)$。两个约束同时满足的概率一般不等于边际概率乘积；应使用联合分布或保守界。对于未经校` | UNVERIFIED | NOT_CHECKED |
| 443 | `theory/12-screening-active-learning.md` | 35 | `P(s\ge s_0)=1-\Phi((s_0-\mu_s)/\sigma_s)` | UNVERIFIED | NOT_CHECKED |
| 444 | `theory/12-screening-active-learning.md` | 39 | `$$y_H(x)=\rho y_L(x)+\delta(x)$$` | UNVERIFIED | NOT_CHECKED |
| 445 | `theory/12-screening-active-learning.md` | 39 | `y_H(x)=\rho y_L(x)+\delta(x)` | UNVERIFIED | NOT_CHECKED |
| 446 | `theory/WORKED_EXAMPLES.md` | 11 | `假设 logD_A=−4+2pH，logD_B=−6+3pH（不同有效斜率仅为示例）。则 $s_{A/B}=2-pH$。pH=1、2、3 时 s=1、0、−1，选择性 α=10、1、0.1。交点由 $` | UNVERIFIED | NOT_CHECKED |
| 447 | `theory/WORKED_EXAMPLES.md` | 11 | `s_{A/B}=2-pH` | UNVERIFIED | NOT_CHECKED |
| 448 | `theory/WORKED_EXAMPLES.md` | 11 | `s=0` | UNVERIFIED | NOT_CHECKED |

## 结论

1. **仓库内没有任何公式被标注过审计状态**——这是 P00 最实质的发现之一。
2. 绝大多数片段是行内符号解释（如 `$D_M$`）；真正需要推导验证的是 `theory/01–12` 下的热力学关系式。
3. **本轮不给出 VERIFIED 或 INVALID**——给出即等于假装验证过。
4. 下一步（可并行于 P01）：对 `theory/01–12` 的核心公式逐条做独立推导 + 数值样例，这是 P06 的前置条件。

## BLOCKED

- **符号推导验证**：环境无 `sympy`；且即使有，推导正确性仍需领域判断，不能自动化。
  ⇒ 本条记为 BLOCKED，须人工或独立 Agent 复核。
