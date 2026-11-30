# Formula Audit

## Summary

- **原始公式总数**（_formulas_merged.json）: 448
- **去重后唯一公式数**: 448
- **当前覆盖**: 448/448 (100%)
- **此前覆盖**: 169/448 (37.7%)
- **漏统计**: 279 条
- **状态分布**: ALL UNVERIFIED

> 本审计覆盖 **448** 条公式。此前版本仅覆盖 169 条（漏统计 279 条）。
> 全部状态为 `UNVERIFIED` —— 未做符号验证（环境无 sympy）。
> 「未验证」不等于「错误」，也不等于「正确」。

## Formula Type Distribution

| 类型 | 数量 | 占比 |
|---|---:|---:|
| text_formula | 288 | 64.3% |
| latex_command | 76 | 17.0% |
| block_math | 72 | 16.1% |
| inline_math | 12 | 2.7% |

## Distribution by Source File

| 来源文件 | 公式数 | 占比 |
|---|---:|---:|
| theory/03-aqueous-speciation.md | 44 | 9.8% |
| theory/10-process.md | 39 | 8.7% |
| theory/11-statistics-uncertainty.md | 38 | 8.5% |
| theory/04-extraction-mechanisms.md | 35 | 7.8% |
| theory/06-molecular-properties.md | 35 | 7.8% |
| theory/12-screening-active-learning.md | 34 | 7.6% |
| theory/01-material-balance.md | 32 | 7.1% |
| theory/07-quantum-chemistry.md | 32 | 7.1% |
| MASTER_RESEARCH_PLAN.md | 30 | 6.7% |
| theory/05-coordination-hydration.md | 30 | 6.7% |
| theory/02-thermodynamic-foundations.md | 28 | 6.2% |
| theory/08-statistical-mechanics-md.md | 28 | 6.2% |
| theory/09-kinetics-transport.md | 28 | 6.2% |
| prompts/P00/PROMPT.md | 4 | 0.9% |
| prompts/P02/PROMPT.md | 4 | 0.9% |
| theory/WORKED_EXAMPLES.md | 3 | 0.7% |
| reports/decision.md | 2 | 0.4% |
| reports/setup.md | 1 | 0.2% |
| standards/AGENT_TEAM_PROTOCOL.md | 1 | 0.2% |

## Formulas

| 序号 | 原始文本 | 来源文件 | 出现次数 | 状态 |
|---|---|---|---|---|
| 1 | `$$S=\sum_i w_i s_i,\qquad 0\le s_i\le 5,\qquad \sum_i w_i=1$$` | MASTER_RESEARCH_PLAN.md:271 | 1 | UNVERIFIED |
| 2 | `S=\sum_i w_i s_i,\qquad 0\le s_i\le 5,\qquad \sum_i w_i=1` | MASTER_RESEARCH_PLAN.md:271 | 1 | UNVERIFIED |
| 3 | `$$D_M=\frac{C_{M,\mathrm{org}}}{C_{M,\mathrm{aq}}}\quad(\text{平衡浓度})$$` | MASTER_RESEARCH_PLAN.md:412 | 1 | UNVERIFIED |
| 4 | `D_M=\frac{C_{M,\mathrm{org}}}{C_{M,\mathrm{aq}}}\quad(\text{平衡浓度})` | MASTER_RESEARCH_PLAN.md:412 | 1 | UNVERIFIED |
| 5 | `$$E_M=\frac{D_M V_{\mathrm{org}}}{D_M V_{\mathrm{org}}+V_{\mathrm{aq}}}\times100\%$$` | MASTER_RESEARCH_PLAN.md:414 | 1 | UNVERIFIED |
| 6 | `E_M=\frac{D_M V_{\mathrm{org}}}{D_M V_{\mathrm{org}}+V_{\mathrm{aq}}}\times100\%` | MASTER_RESEARCH_PLAN.md:414 | 1 | UNVERIFIED |
| 7 | `$$\alpha_{A/B}=\frac{D_A}{D_B}\quad\Longleftrightarrow\quad \log\alpha=\log D_A-\log D_B$$` | MASTER_RESEARCH_PLAN.md:416 | 1 | UNVERIFIED |
| 8 | `\alpha_{A/B}=\frac{D_A}{D_B}\quad\Longleftrightarrow\quad \log\alpha=\log D_A-\log D_B` | MASTER_RESEARCH_PLAN.md:416 | 1 | UNVERIFIED |
| 9 | `$$\sigma_s^2=\sigma_A^2+\sigma_B^2-2\operatorname{Cov}(\log D_A,\log D_B)$$` | MASTER_RESEARCH_PLAN.md:427 | 1 | UNVERIFIED |
| 10 | `\sigma_s^2=\sigma_A^2+\sigma_B^2-2\operatorname{Cov}(\log D_A,\log D_B)` | MASTER_RESEARCH_PLAN.md:427 | 1 | UNVERIFIED |
| 11 | `$$M^{z+}+jL\rightleftharpoons ML_j^{z-jq},\qquad \beta_j=\frac{a_{ML_j}}{a_M a_L^j},\qquad a_i=\g...` | MASTER_RESEARCH_PLAN.md:450 | 1 | UNVERIFIED |
| 12 | `M^{z+}+jL\rightleftharpoons ML_j^{z-jq},\qquad \beta_j=\frac{a_{ML_j}}{a_M a_L^j},\qquad a_i=\gam...` | MASTER_RESEARCH_PLAN.md:450 | 1 | UNVERIFIED |
| 13 | `配体质子化（多元酸逐级解离）：$H_nL\rightleftharpoons H^+ + H_{n-1}L^-$` | MASTER_RESEARCH_PLAN.md:454 | 1 | UNVERIFIED |
| 14 | `H_nL\rightleftharpoons H^+ + H_{n-1}L^-` | MASTER_RESEARCH_PLAN.md:454 | 1 | UNVERIFIED |
| 15 | `$$2HL_{\mathrm{org}}\rightleftharpoons (HL)_{2,\mathrm{org}},\qquad K_{\mathrm{dim}}=\frac{a_{(HL...` | MASTER_RESEARCH_PLAN.md:457 | 1 | UNVERIFIED |
| 16 | `2HL_{\mathrm{org}}\rightleftharpoons (HL)_{2,\mathrm{org}},\qquad K_{\mathrm{dim}}=\frac{a_{(HL)_...` | MASTER_RESEARCH_PLAN.md:457 | 1 | UNVERIFIED |
| 17 | `$$M^{3+}_{\mathrm{aq}}+3HL_{\mathrm{org}}\rightleftharpoons ML_{3,\mathrm{org}}+3H^+_{\mathrm{aq}}$$` | MASTER_RESEARCH_PLAN.md:461 | 1 | UNVERIFIED |
| 18 | `M^{3+}_{\mathrm{aq}}+3HL_{\mathrm{org}}\rightleftharpoons ML_{3,\mathrm{org}}+3H^+_{\mathrm{aq}}` | MASTER_RESEARCH_PLAN.md:461 | 1 | UNVERIFIED |
| 19 | `$$D_M=\frac{\sum_i c_{M,i}^{\mathrm{org}}}{\sum_j c_{M,j}^{\mathrm{aq}}}$$` | MASTER_RESEARCH_PLAN.md:465 | 1 | UNVERIFIED |
| 20 | `D_M=\frac{\sum_i c_{M,i}^{\mathrm{org}}}{\sum_j c_{M,j}^{\mathrm{aq}}}` | MASTER_RESEARCH_PLAN.md:465 | 1 | UNVERIFIED |
| 21 | `pH 斜率分析：$\log D \approx \log K_{\mathrm{ex}}+q\log a_{HL}+q\,\mathrm{pH}+\text{修正项}$，**q 取决于实际反应*...` | MASTER_RESEARCH_PLAN.md:467 | 1 | UNVERIFIED |
| 22 | `\log D \approx \log K_{\mathrm{ex}}+q\log a_{HL}+q\,\mathrm{pH}+\text{修正项}` | MASTER_RESEARCH_PLAN.md:467 | 1 | UNVERIFIED |
| 23 | `$$\Delta G=\Delta G_{\mathrm{dehydration}}+\Delta G_{\mathrm{coordination}}+\Delta G_{\mathrm{reo...` | MASTER_RESEARCH_PLAN.md:533 | 1 | UNVERIFIED |
| 24 | `\Delta G=\Delta G_{\mathrm{dehydration}}+\Delta G_{\mathrm{coordination}}+\Delta G_{\mathrm{reorg...` | MASTER_RESEARCH_PLAN.md:533 | 1 | UNVERIFIED |
| 25 | `- **Model C 物理+ML 混合**：$\hat y=\hat y_{\mathrm{phys}}+f_{\mathrm{ML}}(x_{\mathrm{residual}})$` | MASTER_RESEARCH_PLAN.md:561 | 1 | UNVERIFIED |
| 26 | `\hat y=\hat y_{\mathrm{phys}}+f_{\mathrm{ML}}(x_{\mathrm{residual}})` | MASTER_RESEARCH_PLAN.md:561 | 1 | UNVERIFIED |
| 27 | `$$\mathbf f(x)=[\log\alpha,\ E_{\mathrm{target}},\ Q_{\mathrm{loading}},\ Q_{\mathrm{stripping}},...` | MASTER_RESEARCH_PLAN.md:608 | 1 | UNVERIFIED |
| 28 | `\mathbf f(x)=[\log\alpha,\ E_{\mathrm{target}},\ Q_{\mathrm{loading}},\ Q_{\mathrm{stripping}},\ ...` | MASTER_RESEARCH_PLAN.md:608 | 1 | UNVERIFIED |
| 29 | `$$\alpha_{\mathrm{Nd/Pr}}=\frac{D_{\mathrm{Nd}}}{D_{\mathrm{Pr}}}$$` | MASTER_RESEARCH_PLAN.md:777 | 1 | UNVERIFIED |
| 30 | `\alpha_{\mathrm{Nd/Pr}}=\frac{D_{\mathrm{Nd}}}{D_{\mathrm{Pr}}}` | MASTER_RESEARCH_PLAN.md:777 | 1 | UNVERIFIED |
| 31 | `- \`has_formula\`：是否含数学公式（\`$$\` 或 LaTeX 行内）` | prompts/P00/PROMPT.md:59 | 1 | UNVERIFIED |
| 32 | `\` 或 LaTeX 行内） - \`has_reference_list\`：是否有参考文献段 - \`has_worked_example\`：是否有可复算的数值示例 - \`duplica...` | prompts/P00/PROMPT.md:59 | 1 | UNVERIFIED |
| 33 | `**枚举**所有出现在 \`.md\` 中的公式（\`$$...$$\` 与 \`$...$\`）。对每个公式给出：` | prompts/P00/PROMPT.md:70 | 1 | UNVERIFIED |
| 34 | `...` | prompts/P00/PROMPT.md:70 | 1 | UNVERIFIED |
| 35 | `$$S=\sum_i w_i s_i,\qquad 0\le s_i\le 5,\qquad \sum_i w_i=1$$` | prompts/P02/PROMPT.md:53 | 1 | UNVERIFIED |
| 36 | `S=\sum_i w_i s_i,\qquad 0\le s_i\le 5,\qquad \sum_i w_i=1` | prompts/P02/PROMPT.md:53 | 1 | UNVERIFIED |
| 37 | `**每项 $s_i$ 必须可核查**：` | prompts/P02/PROMPT.md:55 | 1 | UNVERIFIED |
| 38 | `s_i` | prompts/P02/PROMPT.md:55 | 1 | UNVERIFIED |
| 39 | `\| 判断某对是否「近简并」（低 $\lvert\Delta\log D\rvert$）\| 把 D21 的 R²=0.99 当作实验侧结论（那是计算侧）\|` | reports/decision.md:228 | 1 | UNVERIFIED |
| 40 | `\lvert\Delta\log D\rvert` | reports/decision.md:228 | 1 | UNVERIFIED |
| 41 | `\| 侧车位置 \| \`$DSH_HOME/dsh-team-conductor/teams/<rootSessionId>.json\`；本 Team 根 = \`session-0a520...` | reports/setup.md:40 | 1 | UNVERIFIED |
| 42 | `插件侧车位于 $DSH_HOME/dsh-team-conductor/teams/<rootSessionId>.json。备份时考虑该目录与 Workspace。不得手改运行中的侧车；损坏应...` | standards/AGENT_TEAM_PROTOCOL.md:36 | 1 | UNVERIFIED |
| 43 | `设 $V_a,V_o$ 为平衡后相体积（L），$C_{M,a},C_{M,o}$ 为金属总分析浓度（mol/L），$n_{M,0}$ 为初始总物质的量（mol）。无其他损失时：` | theory/01-material-balance.md:7 | 1 | UNVERIFIED |
| 44 | `V_a,V_o` | theory/01-material-balance.md:7 | 1 | UNVERIFIED |
| 45 | `C_{M,a},C_{M,o}` | theory/01-material-balance.md:7 | 1 | UNVERIFIED |
| 46 | `n_{M,0}` | theory/01-material-balance.md:7 | 1 | UNVERIFIED |
| 47 | `$$n_{M,0}=V_aC_{M,a}+V_oC_{M,o}.$$` | theory/01-material-balance.md:9 | 1 | UNVERIFIED |
| 48 | `n_{M,0}=V_aC_{M,a}+V_oC_{M,o}.` | theory/01-material-balance.md:9 | 1 | UNVERIFIED |
| 49 | `$$R_{MB}=100\%\frac{V_aC_{M,a}+V_oC_{M,o}+n_{M,other}}{n_{M,0}}.$$` | theory/01-material-balance.md:13 | 1 | UNVERIFIED |
| 50 | `R_{MB}=100\%\frac{V_aC_{M,a}+V_oC_{M,o}+n_{M,other}}{n_{M,0}}.` | theory/01-material-balance.md:13 | 1 | UNVERIFIED |
| 51 | `$$D_M=C_{M,o}/C_{M,a},\quad r=V_o/V_a,\quad e_M=\frac{D_Mr}{1+D_Mr}.$$` | theory/01-material-balance.md:19 | 1 | UNVERIFIED |
| 52 | `D_M=C_{M,o}/C_{M,a},\quad r=V_o/V_a,\quad e_M=\frac{D_Mr}{1+D_Mr}.` | theory/01-material-balance.md:19 | 1 | UNVERIFIED |
| 53 | `$e$ 为0–1分数，百分数 E=100e。由守恒直接得到 $D_M=e_M/[r(1-e_M)]$、$C_{M,a}=n_{M,0}/(V_a+D_MV_o)$。仅在金属最初全在水相、无损失且...` | theory/01-material-balance.md:21 | 1 | UNVERIFIED |
| 54 | `为0–1分数，百分数 E=100e。由守恒直接得到` | theory/01-material-balance.md:21 | 1 | UNVERIFIED |
| 55 | `C_{M,a}=n_{M,0}/(V_a+D_MV_o)` | theory/01-material-balance.md:21 | 1 | UNVERIFIED |
| 56 | `$$\alpha_{A/B}=D_A/D_B,\quad s_{A/B}=\log_{10}D_A-\log_{10}D_B.$$` | theory/01-material-balance.md:25 | 1 | UNVERIFIED |
| 57 | `\alpha_{A/B}=D_A/D_B,\quad s_{A/B}=\log_{10}D_A-\log_{10}D_B.` | theory/01-material-balance.md:25 | 1 | UNVERIFIED |
| 58 | `固定目标 A 时允许 s 为负，交换方向时 $s_{B/A}=-s_{A/B}$。共存同条件时 $\alpha=(C_{A,o}/C_{B,o})/(C_{A,a}/C_{B,a})$。单金属实...` | theory/01-material-balance.md:27 | 1 | UNVERIFIED |
| 59 | `s_{B/A}=-s_{A/B}` | theory/01-material-balance.md:27 | 1 | UNVERIFIED |
| 60 | `\alpha=(C_{A,o}/C_{B,o})/(C_{A,a}/C_{B,a})` | theory/01-material-balance.md:27 | 1 | UNVERIFIED |
| 61 | `若仅 A、B，初始摩尔数为 $n_A,n_B$：` | theory/01-material-balance.md:31 | 1 | UNVERIFIED |
| 62 | `n_A,n_B` | theory/01-material-balance.md:31 | 1 | UNVERIFIED |
| 63 | `$$x_{A,o}=\frac{n_Ae_A}{n_Ae_A+n_Be_B},\quad F_A=\frac{x_{A,o}}{n_A/(n_A+n_B)}.$$` | theory/01-material-balance.md:33 | 1 | UNVERIFIED |
| 64 | `x_{A,o}=\frac{n_Ae_A}{n_Ae_A+n_Be_B},\quad F_A=\frac{x_{A,o}}{n_A/(n_A+n_B)}.` | theory/01-material-balance.md:33 | 1 | UNVERIFIED |
| 65 | `令 $x=\log_{10}D$：` | theory/01-material-balance.md:39 | 1 | UNVERIFIED |
| 66 | `x=\log_{10}D` | theory/01-material-balance.md:39 | 1 | UNVERIFIED |
| 67 | `$$\frac{\partial e}{\partial x}=\ln10\,e(1-e),\quad \frac{\partial x}{\partial e}=\frac1{\ln10\,e...` | theory/01-material-balance.md:41 | 1 | UNVERIFIED |
| 68 | `\frac{\partial e}{\partial x}=\ln10\,e(1-e),\quad \frac{\partial x}{\partial e}=\frac1{\ln10\,e(1...` | theory/01-material-balance.md:41 | 1 | UNVERIFIED |
| 69 | `各级 D 不变、使用新鲜有机相、第 i 级相体积比 $r_i$ 时，残留分数 $f_{a,N}=\prod_i(1+Dr_i)^{-1}$。相同总比 $r_T$ 等分 N 级：` | theory/01-material-balance.md:47 | 1 | UNVERIFIED |
| 70 | `r_i` | theory/01-material-balance.md:47 | 1 | UNVERIFIED |
| 71 | `f_{a,N}=\prod_i(1+Dr_i)^{-1}` | theory/01-material-balance.md:47 | 1 | UNVERIFIED |
| 72 | `r_T` | theory/01-material-balance.md:47 | 1 | UNVERIFIED |
| 73 | `$$f_{a,N}=(1+Dr_T/N)^{-N}\to e^{-Dr_T}.$$` | theory/01-material-balance.md:49 | 1 | UNVERIFIED |
| 74 | `f_{a,N}=(1+Dr_T/N)^{-N}\to e^{-Dr_T}.` | theory/01-material-balance.md:49 | 1 | UNVERIFIED |
| 75 | `$$\mu_i=\mu_i^\circ+RT\ln a_i,\quad \Delta_rG=\sum_i\nu_i\mu_i=\Delta_rG^\circ+RT\ln Q,\quad Q=\p...` | theory/02-thermodynamic-foundations.md:7 | 1 | UNVERIFIED |
| 76 | `\mu_i=\mu_i^\circ+RT\ln a_i,\quad \Delta_rG=\sum_i\nu_i\mu_i=\Delta_rG^\circ+RT\ln Q,\quad Q=\pro...` | theory/02-thermodynamic-foundations.md:7 | 1 | UNVERIFIED |
| 77 | `产物计量数正，反应物负。活度无量纲，浓度尺度 $a_i=\gamma_i c_i/c^\circ$。平衡时 Q=K：` | theory/02-thermodynamic-foundations.md:9 | 1 | UNVERIFIED |
| 78 | `a_i=\gamma_i c_i/c^\circ` | theory/02-thermodynamic-foundations.md:9 | 1 | UNVERIFIED |
| 79 | `$$\Delta_rG^\circ=-RT\ln K=-RT\ln10\log_{10}K.$$` | theory/02-thermodynamic-foundations.md:11 | 1 | UNVERIFIED |
| 80 | `\Delta_rG^\circ=-RT\ln K=-RT\ln10\log_{10}K.` | theory/02-thermodynamic-foundations.md:11 | 1 | UNVERIFIED |
| 81 | `同一中性物种 X：$X_a\rightleftharpoons X_o$，$K_{tr}=a_{X,o}/a_{X,a}$，$\Delta G_{tr}^\circ=\mu_{X,o}^\cir...` | theory/02-thermodynamic-foundations.md:17 | 1 | UNVERIFIED |
| 82 | `X_a\rightleftharpoons X_o` | theory/02-thermodynamic-foundations.md:17 | 1 | UNVERIFIED |
| 83 | `K_{tr}=a_{X,o}/a_{X,a}` | theory/02-thermodynamic-foundations.md:17 | 1 | UNVERIFIED |
| 84 | `\Delta G_{tr}^\circ=\mu_{X,o}^\circ-\mu_{X,a}^\circ` | theory/02-thermodynamic-foundations.md:17 | 1 | UNVERIFIED |
| 85 | `K_{tr}=(\gamma_o/\gamma_a)D_X` | theory/02-thermodynamic-foundations.md:17 | 1 | UNVERIFIED |
| 86 | `\tilde\mu_i=\mu_i+z_iF\phi` | theory/02-thermodynamic-foundations.md:17 | 1 | UNVERIFIED |
| 87 | `同价态、同计量简化反应：$AL_n(o)+B(a)\rightleftharpoons BL_n(o)+A(a)$。` | theory/02-thermodynamic-foundations.md:21 | 1 | UNVERIFIED |
| 88 | `AL_n(o)+B(a)\rightleftharpoons BL_n(o)+A(a)` | theory/02-thermodynamic-foundations.md:21 | 1 | UNVERIFIED |
| 89 | `$$\Delta G_{ex}^\circ=G^\circ(BL_n,o)+G^\circ(A,a)-G^\circ(AL_n,o)-G^\circ(B,a).$$` | theory/02-thermodynamic-foundations.md:23 | 1 | UNVERIFIED |
| 90 | `\Delta G_{ex}^\circ=G^\circ(BL_n,o)+G^\circ(A,a)-G^\circ(AL_n,o)-G^\circ(B,a).` | theory/02-thermodynamic-foundations.md:23 | 1 | UNVERIFIED |
| 91 | `若配体、质子、阴离子计量相同且主物种与活度近似成立，$K_{ex}=K_B/K_A\approx D_B/D_A$，故` | theory/02-thermodynamic-foundations.md:25 | 1 | UNVERIFIED |
| 92 | `K_{ex}=K_B/K_A\approx D_B/D_A` | theory/02-thermodynamic-foundations.md:25 | 1 | UNVERIFIED |
| 93 | `$$\Delta G_{ex}^\circ\approx RT\ln\alpha_{A/B}.$$` | theory/02-thermodynamic-foundations.md:27 | 1 | UNVERIFIED |
| 94 | `\Delta G_{ex}^\circ\approx RT\ln\alpha_{A/B}.` | theory/02-thermodynamic-foundations.md:27 | 1 | UNVERIFIED |
| 95 | `$$\Delta G_{rxn,sol}^\circ=\Delta G_{rxn,gas}^\circ+\sum_i\nu_i\Delta G_{solv,i}^\circ+\Delta G_{...` | theory/02-thermodynamic-foundations.md:33 | 1 | UNVERIFIED |
| 96 | `\Delta G_{rxn,sol}^\circ=\Delta G_{rxn,gas}^\circ+\sum_i\nu_i\Delta G_{solv,i}^\circ+\Delta G_{st...` | theory/02-thermodynamic-foundations.md:33 | 1 | UNVERIFIED |
| 97 | `$$\Delta G^\circ=\Delta H^\circ-T\Delta S^\circ,\quad \frac{d\ln K}{dT}=\frac{\Delta H^\circ}{RT^...` | theory/02-thermodynamic-foundations.md:39 | 1 | UNVERIFIED |
| 98 | `\Delta G^\circ=\Delta H^\circ-T\Delta S^\circ,\quad \frac{d\ln K}{dT}=\frac{\Delta H^\circ}{RT^2}.` | theory/02-thermodynamic-foundations.md:39 | 1 | UNVERIFIED |
| 99 | `ΔH 恒定时 $\ln(K_2/K_1)=-\Delta H^\circ/R(1/T_2-1/T_1)$。条件 D 拟合通常只能得到表观焓。若 ΔCp 近似常量：$\Delta H(T)=\De...` | theory/02-thermodynamic-foundations.md:41 | 1 | UNVERIFIED |
| 100 | `\ln(K_2/K_1)=-\Delta H^\circ/R(1/T_2-1/T_1)` | theory/02-thermodynamic-foundations.md:41 | 1 | UNVERIFIED |
| 101 | `\Delta H(T)=\Delta H(T_0)+\Delta C_p(T-T_0)` | theory/02-thermodynamic-foundations.md:41 | 1 | UNVERIFIED |
| 102 | `\Delta S(T)=\Delta S(T_0)+\Delta C_p\ln(T/T_0)` | theory/02-thermodynamic-foundations.md:41 | 1 | UNVERIFIED |
| 103 | `$pH=-\log_{10}a_{H^+}$；水活度近似1时 $K_w=a_{H^+}a_{OH^-}$。高盐及高酸时检查水活度、温度及 pH 标度；中性 pH 不总是7。` | theory/03-aqueous-speciation.md:7 | 1 | UNVERIFIED |
| 104 | `pH=-\log_{10}a_{H^+}` | theory/03-aqueous-speciation.md:7 | 1 | UNVERIFIED |
| 105 | `K_w=a_{H^+}a_{OH^-}` | theory/03-aqueous-speciation.md:7 | 1 | UNVERIFIED |
| 106 | `$H_nL$ 逐级解离常数 $K_1,...,K_n$；理想或固定离子强度浓度型常数下 $h=[H^+]/c^\circ$，$P_j=\prod_{i=1}^jK_i$、$P_0=1$：` | theory/03-aqueous-speciation.md:11 | 1 | UNVERIFIED |
| 107 | `H_nL` | theory/03-aqueous-speciation.md:11 | 1 | UNVERIFIED |
| 108 | `K_1,...,K_n` | theory/03-aqueous-speciation.md:11 | 1 | UNVERIFIED |
| 109 | `h=[H^+]/c^\circ` | theory/03-aqueous-speciation.md:11 | 1 | UNVERIFIED |
| 110 | `P_j=\prod_{i=1}^jK_i` | theory/03-aqueous-speciation.md:11 | 1 | UNVERIFIED |
| 111 | `P_0=1` | theory/03-aqueous-speciation.md:11 | 1 | UNVERIFIED |
| 112 | `$$f_j=\frac{P_j h^{n-j}}{\sum_{k=0}^nP_kh^{n-k}}.$$` | theory/03-aqueous-speciation.md:13 | 1 | UNVERIFIED |
| 113 | `f_j=\frac{P_j h^{n-j}}{\sum_{k=0}^nP_kh^{n-k}}.` | theory/03-aqueous-speciation.md:13 | 1 | UNVERIFIED |
| 114 | `j 为失去质子数，$\sum f_j=1$。二元酸完全去质子化比例 $K_1K_2/(h^2+K_1h+K_1K_2)$。这是未络合配体池的分布，不是含金属配合物的总池。` | theory/03-aqueous-speciation.md:15 | 1 | UNVERIFIED |
| 115 | `\sum f_j=1` | theory/03-aqueous-speciation.md:15 | 1 | UNVERIFIED |
| 116 | `K_1K_2/(h^2+K_1h+K_1K_2)` | theory/03-aqueous-speciation.md:15 | 1 | UNVERIFIED |
| 117 | `$$K_j=\frac{a_{ML_j}}{a_{ML_{j-1}}a_L},\quad \beta_j=\prod_{i=1}^jK_i.$$` | theory/03-aqueous-speciation.md:19 | 1 | UNVERIFIED |
| 118 | `K_j=\frac{a_{ML_j}}{a_{ML_{j-1}}a_L},\quad \beta_j=\prod_{i=1}^jK_i.` | theory/03-aqueous-speciation.md:19 | 1 | UNVERIFIED |
| 119 | `固定离子强度浓度常数（浓度统一除以标准浓度）下，结合多项式 $P_M=1+\sum_j\beta_j l^j$：` | theory/03-aqueous-speciation.md:21 | 1 | UNVERIFIED |
| 120 | `P_M=1+\sum_j\beta_j l^j` | theory/03-aqueous-speciation.md:21 | 1 | UNVERIFIED |
| 121 | `$$f_M=1/P_M,\quad f_{ML_j}=\beta_jl^j/P_M,\quad \bar n=\partial\ln P_M/\partial\ln l=\sum_jjf_{ML...` | theory/03-aqueous-speciation.md:23 | 1 | UNVERIFIED |
| 122 | `f_M=1/P_M,\quad f_{ML_j}=\beta_jl^j/P_M,\quad \bar n=\partial\ln P_M/\partial\ln l=\sum_jjf_{ML_j}.` | theory/03-aqueous-speciation.md:23 | 1 | UNVERIFIED |
| 123 | `$M^{z+}+qH_2O\rightleftharpoons M(OH)_q^{(z-q)+}+qH^+$，水活度近似1时 $a_{M(OH)_q}/a_M=K_q^h/a_H^q$。单核、固...` | theory/03-aqueous-speciation.md:29 | 1 | UNVERIFIED |
| 124 | `M^{z+}+qH_2O\rightleftharpoons M(OH)_q^{(z-q)+}+qH^+` | theory/03-aqueous-speciation.md:29 | 1 | UNVERIFIED |
| 125 | `a_{M(OH)_q}/a_M=K_q^h/a_H^q` | theory/03-aqueous-speciation.md:29 | 1 | UNVERIFIED |
| 126 | `$$B_M=1+\sum_qK_q^hh^{-q}+\sum_j\beta_{MX_j}x^j+\cdots,\quad f_{M,free}=1/B_M.$$` | theory/03-aqueous-speciation.md:31 | 1 | UNVERIFIED |
| 127 | `B_M=1+\sum_qK_q^hh^{-q}+\sum_j\beta_{MX_j}x^j+\cdots,\quad f_{M,free}=1/B_M.` | theory/03-aqueous-speciation.md:31 | 1 | UNVERIFIED |
| 128 | `混合配位及聚核需要显式加入。若只考虑目标 ML，定义未形成 ML 的金属、配体分析池，$K'_{ML}=K_{ML}f_{M,free}f_{L,free}$（浓度常数定义一致）。该式不是任意多...` | theory/03-aqueous-speciation.md:33 | 1 | UNVERIFIED |
| 129 | `K'_{ML}=K_{ML}f_{M,free}f_{L,free}` | theory/03-aqueous-speciation.md:33 | 1 | UNVERIFIED |
| 130 | `A、B 与 L 形成1:1络合，浓度型 K 单位 L/mol。$[A]=A_T/(1+K_A[L])$、$[B]=B_T/(1+K_B[L])$：` | theory/03-aqueous-speciation.md:37 | 1 | UNVERIFIED |
| 131 | `[A]=A_T/(1+K_A[L])` | theory/03-aqueous-speciation.md:37 | 1 | UNVERIFIED |
| 132 | `[B]=B_T/(1+K_B[L])` | theory/03-aqueous-speciation.md:37 | 1 | UNVERIFIED |
| 133 | `$$L_T=[L]+\frac{A_TK_A[L]}{1+K_A[L]}+\frac{B_TK_B[L]}{1+K_B[L]}.$$` | theory/03-aqueous-speciation.md:39 | 1 | UNVERIFIED |
| 134 | `L_T=[L]+\frac{A_TK_A[L]}{1+K_A[L]}+\frac{B_TK_B[L]}{1+K_B[L]}.` | theory/03-aqueous-speciation.md:39 | 1 | UNVERIFIED |
| 135 | `在 [0,L_T] 二分求根，验证金属、配体质量闭合。更复杂体系联立元素守恒 $T_E=\sum_i n_{E,i}c_i$ 与电中性 $\sum_i z_ic_i=0$。固定 pH 时明确外部...` | theory/03-aqueous-speciation.md:41 | 1 | UNVERIFIED |
| 136 | `T_E=\sum_i n_{E,i}c_i` | theory/03-aqueous-speciation.md:41 | 1 | UNVERIFIED |
| 137 | `\sum_i z_ic_i=0` | theory/03-aqueous-speciation.md:41 | 1 | UNVERIFIED |
| 138 | `质量摩尔浓度尺度（mol/kg）$I=\frac12\sum_i m_i z_i^2$，Debye–Hückel 极限定律 $\log_{10}\gamma_i=-Az_i^2\sqrt I$，...` | theory/03-aqueous-speciation.md:45 | 1 | UNVERIFIED |
| 139 | `I=\frac12\sum_i m_i z_i^2` | theory/03-aqueous-speciation.md:45 | 1 | UNVERIFIED |
| 140 | `\log_{10}\gamma_i=-Az_i^2\sqrt I` | theory/03-aqueous-speciation.md:45 | 1 | UNVERIFIED |
| 141 | `$$\log_{10}\gamma_i=-Az_i^2\left(\frac{\sqrt I}{1+\sqrt I}-0.3I\right).$$` | theory/03-aqueous-speciation.md:47 | 1 | UNVERIFIED |
| 142 | `\log_{10}\gamma_i=-Az_i^2\left(\frac{\sqrt I}{1+\sqrt I}-0.3I\right).` | theory/03-aqueous-speciation.md:47 | 1 | UNVERIFIED |
| 143 | `$M(OH)_z(s)\rightleftharpoons M^{z+}+zOH^-$，$K_{sp}=a_Ma_{OH}^z$，$SI=\log_{10}(IAP/K_{sp})$。SI>0 ...` | theory/03-aqueous-speciation.md:53 | 1 | UNVERIFIED |
| 144 | `M(OH)_z(s)\rightleftharpoons M^{z+}+zOH^-` | theory/03-aqueous-speciation.md:53 | 1 | UNVERIFIED |
| 145 | `K_{sp}=a_Ma_{OH}^z` | theory/03-aqueous-speciation.md:53 | 1 | UNVERIFIED |
| 146 | `SI=\log_{10}(IAP/K_{sp})` | theory/03-aqueous-speciation.md:53 | 1 | UNVERIFIED |
| 147 | `$$M^{z+}_a+(z+m)HA_o\rightleftharpoons MA_z(HA)_m{}_o+zH^+_a.$$` | theory/04-extraction-mechanisms.md:9 | 1 | UNVERIFIED |
| 148 | `M^{z+}_a+(z+m)HA_o\rightleftharpoons MA_z(HA)_m{}_o+zH^+_a.` | theory/04-extraction-mechanisms.md:9 | 1 | UNVERIFIED |
| 149 | `水相自由金属分数 f_M 已知且活度系数近似恒定时，$D_M\approx K_cf_M[HA]^{z+m}[H^+]^{-z}$。K_c 单位随计量变化，标准化活度 K 无量纲。m 为额外中性...` | theory/04-extraction-mechanisms.md:11 | 1 | UNVERIFIED |
| 150 | `D_M\approx K_cf_M[HA]^{z+m}[H^+]^{-z}` | theory/04-extraction-mechanisms.md:11 | 1 | UNVERIFIED |
| 151 | `$2HA\rightleftharpoons(HA)_2$，$K_d=[(HA)_2]/[HA]^2$；忽略负载及其他聚集时，$C_T=x+2K_dx^2$，$x=[HA]$：` | theory/04-extraction-mechanisms.md:15 | 1 | UNVERIFIED |
| 152 | `2HA\rightleftharpoons(HA)_2` | theory/04-extraction-mechanisms.md:15 | 1 | UNVERIFIED |
| 153 | `K_d=[(HA)_2]/[HA]^2` | theory/04-extraction-mechanisms.md:15 | 1 | UNVERIFIED |
| 154 | `C_T=x+2K_dx^2` | theory/04-extraction-mechanisms.md:15 | 1 | UNVERIFIED |
| 155 | `x=[HA]` | theory/04-extraction-mechanisms.md:15 | 1 | UNVERIFIED |
| 156 | `$$x=\frac{2C_T}{1+\sqrt{1+8K_dC_T}}.$$` | theory/04-extraction-mechanisms.md:17 | 1 | UNVERIFIED |
| 157 | `x=\frac{2C_T}{1+\sqrt{1+8K_dC_T}}.` | theory/04-extraction-mechanisms.md:17 | 1 | UNVERIFIED |
| 158 | `$K_d\to0$ 时趋于 C_T；二聚占酸单元分数 $2K_dx^2/C_T$。高负载须加金属配合物消耗项。` | theory/04-extraction-mechanisms.md:19 | 1 | UNVERIFIED |
| 159 | `K_d\to0` | theory/04-extraction-mechanisms.md:19 | 1 | UNVERIFIED |
| 160 | `2K_dx^2/C_T` | theory/04-extraction-mechanisms.md:19 | 1 | UNVERIFIED |
| 161 | `$M^{z+}_a+zX^-_a+nL_o\rightleftharpoons MX_zL_n(o)$，简化 $D_M\approx K_cf_M[X^-]^z[L]^n$。另一类 $QX_o+...` | theory/04-extraction-mechanisms.md:23 | 1 | UNVERIFIED |
| 162 | `M^{z+}_a+zX^-_a+nL_o\rightleftharpoons MX_zL_n(o)` | theory/04-extraction-mechanisms.md:23 | 1 | UNVERIFIED |
| 163 | `D_M\approx K_cf_M[X^-]^z[L]^n` | theory/04-extraction-mechanisms.md:23 | 1 | UNVERIFIED |
| 164 | `QX_o+[MX_{z+1}]^-_a\rightleftharpoons Q[MX_{z+1}]_o+X^-_a` | theory/04-extraction-mechanisms.md:23 | 1 | UNVERIFIED |
| 165 | `$$\log D=b+\nu_HpH+n\log a_L.$$` | theory/04-extraction-mechanisms.md:27 | 1 | UNVERIFIED |
| 166 | `\log D=b+\nu_HpH+n\log a_L.` | theory/04-extraction-mechanisms.md:27 | 1 | UNVERIFIED |
| 167 | `$$pH_{50}=(-\log r-b-n\log a_L)/\nu_H.$$` | theory/04-extraction-mechanisms.md:31 | 1 | UNVERIFIED |
| 168 | `pH_{50}=(-\log r-b-n\log a_L)/\nu_H.` | theory/04-extraction-mechanisms.md:31 | 1 | UNVERIFIED |
| 169 | `若两金属斜率相同 k、其他条件一致，则 $s_{A/B}=k(pH_{50,B}-pH_{50,A})$。总浓度斜率受二聚、耗竭影响；整数斜率也不唯一证明配位构型。` | theory/04-extraction-mechanisms.md:33 | 1 | UNVERIFIED |
| 170 | `s_{A/B}=k(pH_{50,B}-pH_{50,A})` | theory/04-extraction-mechanisms.md:33 | 1 | UNVERIFIED |
| 171 | `若 $D=\sum_jD_j$ 且 $D_j=c_j10^{\nu_jpH}a_L^{n_j}$、其他变量固定，则` | theory/04-extraction-mechanisms.md:37 | 1 | UNVERIFIED |
| 172 | `D=\sum_jD_j` | theory/04-extraction-mechanisms.md:37 | 1 | UNVERIFIED |
| 173 | `D_j=c_j10^{\nu_jpH}a_L^{n_j}` | theory/04-extraction-mechanisms.md:37 | 1 | UNVERIFIED |
| 174 | `$$\frac{d\log D}{dpH}=\sum_jw_j\nu_j,\quad w_j=D_j/D.$$` | theory/04-extraction-mechanisms.md:39 | 1 | UNVERIFIED |
| 175 | `\frac{d\log D}{dpH}=\sum_jw_j\nu_j,\quad w_j=D_j/D.` | theory/04-extraction-mechanisms.md:39 | 1 | UNVERIFIED |
| 176 | `经验协同指标 $S=D_{mix}/(D_{L_1}+D_{L_2})$，仅在明确单剂浓度基准和同条件比较下有意义；不是通用平衡常数，S>1 不证明微观机制或更高选择性。` | theory/04-extraction-mechanisms.md:45 | 1 | UNVERIFIED |
| 177 | `S=D_{mix}/(D_{L_1}+D_{L_2})` | theory/04-extraction-mechanisms.md:45 | 1 | UNVERIFIED |
| 178 | `$$C_{L,T}=[HA]+2[(HA)_2]+\sum_{M,j}n_{Mj}[ML_j]_o.$$` | theory/04-extraction-mechanisms.md:47 | 1 | UNVERIFIED |
| 179 | `C_{L,T}=[HA]+2[(HA)_2]+\sum_{M,j}n_{Mj}[ML_j]_o.` | theory/04-extraction-mechanisms.md:47 | 1 | UNVERIFIED |
| 180 | `每金属消耗 n 个酸单元时，单金属理论负载上界 $C_{M,o}\le C_{L,T}/n$，实际可能更低。共存竞争负载使 D 改变，需要联立两相守恒。` | theory/04-extraction-mechanisms.md:49 | 1 | UNVERIFIED |
| 181 | `C_{M,o}\le C_{L,T}/n` | theory/04-extraction-mechanisms.md:49 | 1 | UNVERIFIED |
| 182 | `过渡金属常见离子近似 d 电子数 = 族序数 − 氧化态（需核对实际电子构型）。镧系 Ln³⁺ 的形式 4f 数依 La³⁺=4f⁰ 至 Lu³⁺=4f¹⁴ 增加。自旋多重度 $2S+1$，纯自...` | theory/05-coordination-hydration.md:7 | 1 | UNVERIFIED |
| 183 | `2S+1` | theory/05-coordination-hydration.md:7 | 1 | UNVERIFIED |
| 184 | `\langle S^2\rangle=S(S+1)` | theory/05-coordination-hydration.md:7 | 1 | UNVERIFIED |
| 185 | `S=n/2` | theory/05-coordination-hydration.md:7 | 1 | UNVERIFIED |
| 186 | `\mu=\sqrt{n(n+2)}\mu_B` | theory/05-coordination-hydration.md:7 | 1 | UNVERIFIED |
| 187 | `$$E_{CF}=(-0.4n_{t_{2g}}+0.6n_{e_g})\Delta_o.$$` | theory/05-coordination-hydration.md:11 | 1 | UNVERIFIED |
| 188 | `E_{CF}=(-0.4n_{t_{2g}}+0.6n_{e_g})\Delta_o.` | theory/05-coordination-hydration.md:11 | 1 | UNVERIFIED |
| 189 | `$$\Delta G_{Born}=-\frac{N_A z^2e^2}{8\pi\epsilon_0r}(1-\epsilon_r^{-1}).$$` | theory/05-coordination-hydration.md:19 | 1 | UNVERIFIED |
| 190 | `\Delta G_{Born}=-\frac{N_A z^2e^2}{8\pi\epsilon_0r}(1-\epsilon_r^{-1}).` | theory/05-coordination-hydration.md:19 | 1 | UNVERIFIED |
| 191 | `对中性配体 L，$[M(H_2O)_n]^{z+}+L\rightleftharpoons[M(L)(H_2O)_{n-k}]^{z+}+kH_2O$：` | theory/05-coordination-hydration.md:25 | 1 | UNVERIFIED |
| 192 | `[M(H_2O)_n]^{z+}+L\rightleftharpoons[M(L)(H_2O)_{n-k}]^{z+}+kH_2O` | theory/05-coordination-hydration.md:25 | 1 | UNVERIFIED |
| 193 | `$$\Delta G_{sub}=G_{ML,w}+k\mu_w-G_{M,w}-G_L.$$` | theory/05-coordination-hydration.md:27 | 1 | UNVERIFIED |
| 194 | `\Delta G_{sub}=G_{ML,w}+k\mu_w-G_{M,w}-G_L.` | theory/05-coordination-hydration.md:27 | 1 | UNVERIFIED |
| 195 | `水的化学势应对应水相溶剂标准态或明确的其他参考。不同电荷配体需改写质子/离子守恒；不能把脱水代价简单设为 k 倍平均水合能。对 A、B 的同计量置换，$\Delta\Delta G=\Delta...` | theory/05-coordination-hydration.md:29 | 1 | UNVERIFIED |
| 196 | `\Delta\Delta G=\Delta G_{sub,B}-\Delta G_{sub,A}` | theory/05-coordination-hydration.md:29 | 1 | UNVERIFIED |
| 197 | `在固定几何下定义碎片变形能 $E_{def,L}=E_L(R_{bound})-E_L(R_{free})$，相互作用能 $E_{int}=E_{ML}(R)-E_M(R_M)-E_L(R_L)...` | theory/05-coordination-hydration.md:33 | 1 | UNVERIFIED |
| 198 | `E_{def,L}=E_L(R_{bound})-E_L(R_{free})` | theory/05-coordination-hydration.md:33 | 1 | UNVERIFIED |
| 199 | `E_{int}=E_{ML}(R)-E_M(R_M)-E_L(R_L)` | theory/05-coordination-hydration.md:33 | 1 | UNVERIFIED |
| 200 | `\Delta E_{bind}=E_{int}+\sum E_{def}` | theory/05-coordination-hydration.md:33 | 1 | UNVERIFIED |
| 201 | `$$\bar r=\frac{1}{n}\sum_i r_i,\quad \sigma_r=\sqrt{\frac1n\sum_i(r_i-\bar r)^2},\quad \theta_{ij...` | theory/05-coordination-hydration.md:37 | 1 | UNVERIFIED |
| 202 | `\bar r=\frac{1}{n}\sum_i r_i,\quad \sigma_r=\sqrt{\frac1n\sum_i(r_i-\bar r)^2},\quad \theta_{ij}=...` | theory/05-coordination-hydration.md:37 | 1 | UNVERIFIED |
| 203 | `距离以 Å 表示，角用度或弧度且注明；对不同供体元素分别统计。可计算软配位数 $CN=\sum_i[1+(r_i/r_0)^p]^{-1}$，r0、p 是模型选择并需敏感性分析。与 Shanno...` | theory/05-coordination-hydration.md:39 | 1 | UNVERIFIED |
| 204 | `CN=\sum_i[1+(r_i/r_0)^p]^{-1}` | theory/05-coordination-hydration.md:39 | 1 | UNVERIFIED |
| 205 | `若游离配体中仅比例 $p_{ready}$ 的构型可结合，且快速平衡、结合态定义清楚，选择该子系综的自由能代价 $\Delta G_{prep}=-RT\ln p_{ready}$。例如 p=0...` | theory/05-coordination-hydration.md:43 | 1 | UNVERIFIED |
| 206 | `p_{ready}` | theory/05-coordination-hydration.md:43 | 1 | UNVERIFIED |
| 207 | `\Delta G_{prep}=-RT\ln p_{ready}` | theory/05-coordination-hydration.md:43 | 1 | UNVERIFIED |
| 208 | `对 $Ox+ne^-\rightleftharpoons Red$，Nernst 方程 $E=E^\circ-(RT/nF)\ln(a_{Red}/a_{Ox})$；若反应涉及质子、配体或水，则...` | theory/05-coordination-hydration.md:47 | 1 | UNVERIFIED |
| 209 | `Ox+ne^-\rightleftharpoons Red` | theory/05-coordination-hydration.md:47 | 1 | UNVERIFIED |
| 210 | `E=E^\circ-(RT/nF)\ln(a_{Red}/a_{Ox})` | theory/05-coordination-hydration.md:47 | 1 | UNVERIFIED |
| 211 | `0.05916/n` | theory/05-coordination-hydration.md:47 | 1 | UNVERIFIED |
| 212 | `对 HA 解离 $\Delta G_a^\circ=RT\ln10\,pK_a$。pKa 必须注明溶剂、温度、离子强度及实验/计算来源。辛醇水分配系数：$P=[HA]_{oct}/[HA]_w$...` | theory/06-molecular-properties.md:7 | 1 | UNVERIFIED |
| 213 | `\Delta G_a^\circ=RT\ln10\,pK_a` | theory/06-molecular-properties.md:7 | 1 | UNVERIFIED |
| 214 | `P=[HA]_{oct}/[HA]_w` | theory/06-molecular-properties.md:7 | 1 | UNVERIFIED |
| 215 | `\log P=\log_{10}P` | theory/06-molecular-properties.md:7 | 1 | UNVERIFIED |
| 216 | `$$D_{oct/w}=\frac{P}{1+10^{pH-pK_a}},\quad \log D_{oct/w}=\log P-\log_{10}(1+10^{pH-pK_a}).$$` | theory/06-molecular-properties.md:9 | 1 | UNVERIFIED |
| 217 | `D_{oct/w}=\frac{P}{1+10^{pH-pK_a}},\quad \log D_{oct/w}=\log P-\log_{10}(1+10^{pH-pK_a}).` | theory/06-molecular-properties.md:9 | 1 | UNVERIFIED |
| 218 | `这与金属萃取 D 完全不同。单质子碱 B 则在对应近似下 $D=P/(1+10^{pK_a(BH^+)-pH})$。对多元配体、离子对、多相聚集需显式物种模型。` | theory/06-molecular-properties.md:11 | 1 | UNVERIFIED |
| 219 | `D=P/(1+10^{pK_a(BH^+)-pH})` | theory/06-molecular-properties.md:11 | 1 | UNVERIFIED |
| 220 | `$$S_{mol/L}=\frac{S_{g/L}}{M_{g/mol}},\quad \log S=\log_{10}(S_{mol/L}/1\,\mathrm{mol/L}).$$` | theory/06-molecular-properties.md:15 | 1 | UNVERIFIED |
| 221 | `S_{mol/L}=\frac{S_{g/L}}{M_{g/mol}},\quad \log S=\log_{10}(S_{mol/L}/1\,\mathrm{mol/L}).` | theory/06-molecular-properties.md:15 | 1 | UNVERIFIED |
| 222 | `一元酸的理想表观溶解度 $S=S_0(1+10^{pH-pK_a})$（同一中性固相控制、无盐析或其他固相）。碱对应 $S=S_0(1+10^{pK_a-pH})$。对液态萃取剂/混合相不能把该...` | theory/06-molecular-properties.md:17 | 1 | UNVERIFIED |
| 223 | `S=S_0(1+10^{pH-pK_a})` | theory/06-molecular-properties.md:17 | 1 | UNVERIFIED |
| 224 | `S=S_0(1+10^{pK_a-pH})` | theory/06-molecular-properties.md:17 | 1 | UNVERIFIED |
| 225 | `若已知自由萃取剂在两相总分析浓度比 $D_L$，无损耗且两相体积比 r，则水相残留比例 $1/(1+rD_L)$。需把化学降解、夹带和机械损耗分开测量。` | theory/06-molecular-properties.md:19 | 1 | UNVERIFIED |
| 226 | `D_L` | theory/06-molecular-properties.md:19 | 1 | UNVERIFIED |
| 227 | `1/(1+rD_L)` | theory/06-molecular-properties.md:19 | 1 | UNVERIFIED |
| 228 | `$$\rho=m/V,\quad \eta=\tau/\dot\gamma,\quad \nu=\eta/\rho.$$` | theory/06-molecular-properties.md:23 | 1 | UNVERIFIED |
| 229 | `\rho=m/V,\quad \eta=\tau/\dot\gamma,\quad \nu=\eta/\rho.` | theory/06-molecular-properties.md:23 | 1 | UNVERIFIED |
| 230 | `动态黏度 η 单位 Pa·s，运动黏度 ν 单位 m²/s；1 mPa·s=1 cP。非牛顿流体需要剪切速率。Stokes–Einstein 模型 $D_{diff}=k_BT/(6\pi\et...` | theory/06-molecular-properties.md:25 | 1 | UNVERIFIED |
| 231 | `D_{diff}=k_BT/(6\pi\eta r_h)` | theory/06-molecular-properties.md:25 | 1 | UNVERIFIED |
| 232 | `$$\boldsymbol\mu=\sum_iq_i\mathbf r_i,\quad \mu_i^{ind}=\sum_j\alpha_{ij}E_j,\quad \bar\alpha=\ma...` | theory/06-molecular-properties.md:29 | 1 | UNVERIFIED |
| 233 | `\boldsymbol\mu=\sum_iq_i\mathbf r_i,\quad \mu_i^{ind}=\sum_j\alpha_{ij}E_j,\quad \bar\alpha=\math...` | theory/06-molecular-properties.md:29 | 1 | UNVERIFIED |
| 234 | `偶极的点电荷形式为近似；带电体系偶极依赖原点，须统一定义。极化率 SI 与常见 Å³ 极化率体积不同，$\alpha_{vol}=\alpha_{SI}/(4\pi\epsilon_0)$。Cl...` | theory/06-molecular-properties.md:31 | 1 | UNVERIFIED |
| 235 | `\alpha_{vol}=\alpha_{SI}/(4\pi\epsilon_0)` | theory/06-molecular-properties.md:31 | 1 | UNVERIFIED |
| 236 | `$$\frac{\epsilon_r-1}{\epsilon_r+2}=\frac{N\alpha_{SI}}{3\epsilon_0}.$$` | theory/06-molecular-properties.md:33 | 1 | UNVERIFIED |
| 237 | `\frac{\epsilon_r-1}{\epsilon_r+2}=\frac{N\alpha_{SI}}{3\epsilon_0}.` | theory/06-molecular-properties.md:33 | 1 | UNVERIFIED |
| 238 | `N 为数密度；永久偶极、关联和离子导电令静态介电响应复杂。不能用单分子偶极直接推断混合萃取相 ε。若无磁且透明频段，$n^2\approx\epsilon_r(\omega)$，非静态值。` | theory/06-molecular-properties.md:35 | 1 | UNVERIFIED |
| 239 | `n^2\approx\epsilon_r(\omega)` | theory/06-molecular-properties.md:35 | 1 | UNVERIFIED |
| 240 | `理想混合体积近似 $V=\sum_i n_i V_i^*$，因此 $\rho=(\sum n_iM_i)/V$。实际偏离用过量摩尔体积 $V^E=V_m-\sum_i x_i V_i^*$。过量...` | theory/06-molecular-properties.md:39 | 1 | UNVERIFIED |
| 241 | `V=\sum_i n_i V_i^*` | theory/06-molecular-properties.md:39 | 1 | UNVERIFIED |
| 242 | `\rho=(\sum n_iM_i)/V` | theory/06-molecular-properties.md:39 | 1 | UNVERIFIED |
| 243 | `V^E=V_m-\sum_i x_i V_i^*` | theory/06-molecular-properties.md:39 | 1 | UNVERIFIED |
| 244 | `RT\ln\gamma_i=\partial(nG^E)/\partial n_i` | theory/06-molecular-properties.md:39 | 1 | UNVERIFIED |
| 245 | `二值指纹 Tanimoto $T=c/(a+b-c)$，a、b 为置位数，c 为公共置位数。必须固定指纹半径、长度、手性及标准化，T 不是物理相互作用强度。供体原子计数不等于可接近供体数；配体质...` | theory/06-molecular-properties.md:43 | 1 | UNVERIFIED |
| 246 | `T=c/(a+b-c)` | theory/06-molecular-properties.md:43 | 1 | UNVERIFIED |
| 247 | `Born–Oppenheimer 近似下 $\hat H_e\Psi=E_e\Psi$；Kohn–Sham 方程（原子单位）` | theory/07-quantum-chemistry.md:7 | 1 | UNVERIFIED |
| 248 | `\hat H_e\Psi=E_e\Psi` | theory/07-quantum-chemistry.md:7 | 1 | UNVERIFIED |
| 249 | `$$[-\tfrac12\nabla^2+v_{ext}+v_H+v_{xc}]\phi_i=\varepsilon_i\phi_i,\quad \rho(\mathbf r)=\sum_i f...` | theory/07-quantum-chemistry.md:9 | 1 | UNVERIFIED |
| 250 | `[-\tfrac12\nabla^2+v_{ext}+v_H+v_{xc}]\phi_i=\varepsilon_i\phi_i,\quad \rho(\mathbf r)=\sum_i f_i...` | theory/07-quantum-chemistry.md:9 | 1 | UNVERIFIED |
| 251 | `$$\Delta E=\sum_i\nu_iE_i,\quad G=E_{elec}+E_{ZPE}+\Delta H_{thermal}-TS.$$` | theory/07-quantum-chemistry.md:15 | 1 | UNVERIFIED |
| 252 | `\Delta E=\sum_i\nu_iE_i,\quad G=E_{elec}+E_{ZPE}+\Delta H_{thermal}-TS.` | theory/07-quantum-chemistry.md:15 | 1 | UNVERIFIED |
| 253 | `以软件输出定义为准，避免 ZPE 被加两次。$E_{ZPE}=\frac12\sum_jh\nu_j$（每分子，乘 N_A 转每摩尔）；频率 $\nu_j$ 为 Hz，若使用波数则 $h c\t...` | theory/07-quantum-chemistry.md:17 | 1 | UNVERIFIED |
| 254 | `E_{ZPE}=\frac12\sum_jh\nu_j` | theory/07-quantum-chemistry.md:17 | 1 | UNVERIFIED |
| 255 | `\nu_j` | theory/07-quantum-chemistry.md:17 | 1 | UNVERIFIED |
| 256 | `h c\tilde\nu_j` | theory/07-quantum-chemistry.md:17 | 1 | UNVERIFIED |
| 257 | `$u=h\nu/(k_BT)$，谐振子每摩尔振动熵：` | theory/07-quantum-chemistry.md:21 | 1 | UNVERIFIED |
| 258 | `u=h\nu/(k_BT)` | theory/07-quantum-chemistry.md:21 | 1 | UNVERIFIED |
| 259 | `$$S_{vib}=R\sum_j[u_j/(e^{u_j}-1)-\ln(1-e^{-u_j})].$$` | theory/07-quantum-chemistry.md:23 | 1 | UNVERIFIED |
| 260 | `S_{vib}=R\sum_j[u_j/(e^{u_j}-1)-\ln(1-e^{-u_j})].` | theory/07-quantum-chemistry.md:23 | 1 | UNVERIFIED |
| 261 | `理想气体 $c=p/(RT)$，从 1 atm 到 1 mol/L，每个溶质：` | theory/07-quantum-chemistry.md:29 | 1 | UNVERIFIED |
| 262 | `c=p/(RT)` | theory/07-quantum-chemistry.md:29 | 1 | UNVERIFIED |
| 263 | `$$G^\circ_{1M}-G^\circ_{1atm}=RT\ln(c^\circ RT/p^\circ).$$` | theory/07-quantum-chemistry.md:31 | 1 | UNVERIFIED |
| 264 | `G^\circ_{1M}-G^\circ_{1atm}=RT\ln(c^\circ RT/p^\circ).` | theory/07-quantum-chemistry.md:31 | 1 | UNVERIFIED |
| 265 | `298.15 K、1 atm 时约 +7.93 kJ/mol；反应修正乘 $\Delta\nu=\sum_i\nu_i$，如 A+B→AB 为 −7.93 kJ/mol。若溶剂化模型已经包含转换...` | theory/07-quantum-chemistry.md:33 | 1 | UNVERIFIED |
| 266 | `\Delta\nu=\sum_i\nu_i` | theory/07-quantum-chemistry.md:33 | 1 | UNVERIFIED |
| 267 | `$$G_{ens}=G_{min}-RT\ln\sum_i g_i e^{-(G_i-G_{min})/(RT)},\quad p_i=\frac{g_i e^{-(G_i-G_{min})/(...` | theory/07-quantum-chemistry.md:37 | 1 | UNVERIFIED |
| 268 | `G_{ens}=G_{min}-RT\ln\sum_i g_i e^{-(G_i-G_{min})/(RT)},\quad p_i=\frac{g_i e^{-(G_i-G_{min})/(RT...` | theory/07-quantum-chemistry.md:37 | 1 | UNVERIFIED |
| 269 | `$g_i$ 是未重复计数的简并度。系综仅能合并相同组成、电荷、参考态且热力学可比较的状态。不同配体数或水合数须经反应循环或固定化学势的半巨正则权重比较。两等能独立构型的自由能比单构型低 $RT\...` | theory/07-quantum-chemistry.md:39 | 1 | UNVERIFIED |
| 270 | `g_i` | theory/07-quantum-chemistry.md:39 | 1 | UNVERIFIED |
| 271 | `RT\ln2\approx1.72` | theory/07-quantum-chemistry.md:39 | 1 | UNVERIFIED |
| 272 | `\langle X\rangle=\sum p_iX_i` | theory/07-quantum-chemistry.md:39 | 1 | UNVERIFIED |
| 273 | `Counterpoise 形式 $E_{int}^{CP}=E_{AB}^{AB}-E_A^{AB}-E_B^{AB}$，上标指使用整个复合物基组（ghost），片段保持复合物几何。对金属、不同...` | theory/07-quantum-chemistry.md:43 | 1 | UNVERIFIED |
| 274 | `E_{int}^{CP}=E_{AB}^{AB}-E_A^{AB}-E_B^{AB}` | theory/07-quantum-chemistry.md:43 | 1 | UNVERIFIED |
| 275 | `差分模型误差应按配对反应评估：$\delta_i=\Delta G_i^{high}-\Delta G_i^{low}$，报告平均偏差、分布及方法敏感性。不同方法差值不自动等于概率标准差，尤其不...` | theory/07-quantum-chemistry.md:45 | 1 | UNVERIFIED |
| 276 | `\delta_i=\Delta G_i^{high}-\Delta G_i^{low}` | theory/07-quantum-chemistry.md:45 | 1 | UNVERIFIED |
| 277 | `区分标量相对论与自旋轨道耦合；4f-in-core ECP 不能用于直接解释被冻结的 4f 电子性质。开放壳层比较可行多重度及几何；$\langle S^2\rangle$ 只是诊断之一，不能自...` | theory/07-quantum-chemistry.md:49 | 1 | UNVERIFIED |
| 278 | `\langle S^2\rangle` | theory/07-quantum-chemistry.md:49 | 1 | UNVERIFIED |
| 279 | `NVT 正则系综 $Z=\sum_s e^{-\beta E_s}$，$A=-k_BT\ln Z$，$\beta=1/(k_BT)$。NPT 对应 Gibbs 自由能及等温等压配分函数；不能任意...` | theory/08-statistical-mechanics-md.md:7 | 1 | UNVERIFIED |
| 280 | `Z=\sum_s e^{-\beta E_s}` | theory/08-statistical-mechanics-md.md:7 | 1 | UNVERIFIED |
| 281 | `A=-k_BT\ln Z` | theory/08-statistical-mechanics-md.md:7 | 1 | UNVERIFIED |
| 282 | `\beta=1/(k_BT)` | theory/08-statistical-mechanics-md.md:7 | 1 | UNVERIFIED |
| 283 | `\langle X\rangle=\sum_s p_sX_s` | theory/08-statistical-mechanics-md.md:7 | 1 | UNVERIFIED |
| 284 | `$$m_i\ddot{\mathbf r}_i=-\nabla_iU,\quad U=U_{bond}+U_{angle}+U_{torsion}+U_{nb}.$$` | theory/08-statistical-mechanics-md.md:11 | 1 | UNVERIFIED |
| 285 | `m_i\ddot{\mathbf r}_i=-\nabla_iU,\quad U=U_{bond}+U_{angle}+U_{torsion}+U_{nb}.` | theory/08-statistical-mechanics-md.md:11 | 1 | UNVERIFIED |
| 286 | `常见非键项 $4\epsilon[(\sigma/r)^{12}-(\sigma/r)^6]+q_iq_j/(4\pi\epsilon_0r)$。多价金属力场可能过度或不足结合；非极化固定电荷模...` | theory/08-statistical-mechanics-md.md:13 | 1 | UNVERIFIED |
| 287 | `4\epsilon[(\sigma/r)^{12}-(\sigma/r)^6]+q_iq_j/(4\pi\epsilon_0r)` | theory/08-statistical-mechanics-md.md:13 | 1 | UNVERIFIED |
| 288 | `$$g_{AB}(r)=\rho_B(r)/\rho_B^{bulk},\quad CN_{AB}(r_c)=4\pi\rho_B\int_0^{r_c}g_{AB}(r)r^2dr.$$` | theory/08-statistical-mechanics-md.md:17 | 1 | UNVERIFIED |
| 289 | `g_{AB}(r)=\rho_B(r)/\rho_B^{bulk},\quad CN_{AB}(r_c)=4\pi\rho_B\int_0^{r_c}g_{AB}(r)r^2dr.` | theory/08-statistical-mechanics-md.md:17 | 1 | UNVERIFIED |
| 290 | `$$D_{diff}=\lim_{t\to\infty}\frac{\langle\|\mathbf r(t)-\mathbf r(0)\|^2\rangle}{6t}.$$` | theory/08-statistical-mechanics-md.md:21 | 1 | UNVERIFIED |
| 291 | `D_{diff}=\lim_{t\to\infty}\frac{\langle\|\mathbf r(t)-\mathbf r(0)\|^2\rangle}{6t}.` | theory/08-statistical-mechanics-md.md:21 | 1 | UNVERIFIED |
| 292 | `$$F(q)=-k_BT\ln P(q)+C.$$` | theory/08-statistical-mechanics-md.md:27 | 1 | UNVERIFIED |
| 293 | `F(q)=-k_BT\ln P(q)+C.` | theory/08-statistical-mechanics-md.md:27 | 1 | UNVERIFIED |
| 294 | `概率密度依赖坐标度量与 Jacobian；对于均匀稀溶液的径向对关联，$w(r)=-k_BT\ln g(r)+C$，不能直接用未校正的径向直方图等同。Umbrella 偏置 $U_i(q)=\t...` | theory/08-statistical-mechanics-md.md:29 | 1 | UNVERIFIED |
| 295 | `w(r)=-k_BT\ln g(r)+C` | theory/08-statistical-mechanics-md.md:29 | 1 | UNVERIFIED |
| 296 | `U_i(q)=\tfrac12k_i(q-q_i)^2` | theory/08-statistical-mechanics-md.md:29 | 1 | UNVERIFIED |
| 297 | `$$\Delta F_{A\to B}=-k_BT\ln\langle e^{-\beta(U_B-U_A)}\rangle_A.$$` | theory/08-statistical-mechanics-md.md:35 | 1 | UNVERIFIED |
| 298 | `\Delta F_{A\to B}=-k_BT\ln\langle e^{-\beta(U_B-U_A)}\rangle_A.` | theory/08-statistical-mechanics-md.md:35 | 1 | UNVERIFIED |
| 299 | `热力学积分 $\Delta F=\int_0^1\langle\partial U/\partial\lambda\rangle_\lambda d\lambda$（NVT；NPT 对应 G）。...` | theory/08-statistical-mechanics-md.md:37 | 1 | UNVERIFIED |
| 300 | `\Delta F=\int_0^1\langle\partial U/\partial\lambda\rangle_\lambda d\lambda` | theory/08-statistical-mechanics-md.md:37 | 1 | UNVERIFIED |
| 301 | `$$\gamma=\frac{L_z}{2}\left[P_{zz}-\frac{P_{xx}+P_{yy}}2\right].$$` | theory/08-statistical-mechanics-md.md:43 | 1 | UNVERIFIED |
| 302 | `\gamma=\frac{L_z}{2}\left[P_{zz}-\frac{P_{xx}+P_{yy}}2\right].` | theory/08-statistical-mechanics-md.md:43 | 1 | UNVERIFIED |
| 303 | `对均匀时间序列，$g=1+2\sum_{k\ge1}\rho_k$（实际截断需说明），$N_{eff}\approx N/g$。$SE\approx s/\sqrt{N_{eff}}$。不可把每...` | theory/08-statistical-mechanics-md.md:49 | 1 | UNVERIFIED |
| 304 | `g=1+2\sum_{k\ge1}\rho_k` | theory/08-statistical-mechanics-md.md:49 | 1 | UNVERIFIED |
| 305 | `N_{eff}\approx N/g` | theory/08-statistical-mechanics-md.md:49 | 1 | UNVERIFIED |
| 306 | `SE\approx s/\sqrt{N_{eff}}` | theory/08-statistical-mechanics-md.md:49 | 1 | UNVERIFIED |
| 307 | `一阶可逆模型 $A\rightleftharpoons B$，$d[B]/dt=k_f[A]-k_b[B]$；若总量固定且同相同计量，$K_c=k_f/k_b$，松弛时间 $\tau=(k_f+...` | theory/09-kinetics-transport.md:7 | 1 | UNVERIFIED |
| 308 | `A\rightleftharpoons B` | theory/09-kinetics-transport.md:7 | 1 | UNVERIFIED |
| 309 | `d[B]/dt=k_f[A]-k_b[B]` | theory/09-kinetics-transport.md:7 | 1 | UNVERIFIED |
| 310 | `K_c=k_f/k_b` | theory/09-kinetics-transport.md:7 | 1 | UNVERIFIED |
| 311 | `\tau=(k_f+k_b)^{-1}` | theory/09-kinetics-transport.md:7 | 1 | UNVERIFIED |
| 312 | `$$k=A\exp(-E_a/RT),\quad \ln(k_2/k_1)=-\frac{E_a}{R}(1/T_2-1/T_1).$$` | theory/09-kinetics-transport.md:11 | 1 | UNVERIFIED |
| 313 | `k=A\exp(-E_a/RT),\quad \ln(k_2/k_1)=-\frac{E_a}{R}(1/T_2-1/T_1).` | theory/09-kinetics-transport.md:11 | 1 | UNVERIFIED |
| 314 | `$$k=\kappa\frac{k_BT}{h}\exp(-\Delta G^\ddagger/RT).$$` | theory/09-kinetics-transport.md:15 | 1 | UNVERIFIED |
| 315 | `k=\kappa\frac{k_BT}{h}\exp(-\Delta G^\ddagger/RT).` | theory/09-kinetics-transport.md:15 | 1 | UNVERIFIED |
| 316 | `Fick 定律 $\mathbf J=-D_{diff}\nabla c$，J 为 mol m⁻² s⁻¹；恒定扩散系数且无对流/反应时 $\partial c/\partial t=D_{di...` | theory/09-kinetics-transport.md:21 | 1 | UNVERIFIED |
| 317 | `\mathbf J=-D_{diff}\nabla c` | theory/09-kinetics-transport.md:21 | 1 | UNVERIFIED |
| 318 | `\partial c/\partial t=D_{diff}\nabla^2c` | theory/09-kinetics-transport.md:21 | 1 | UNVERIFIED |
| 319 | `t_D\sim L^2/D_{diff}` | theory/09-kinetics-transport.md:21 | 1 | UNVERIFIED |
| 320 | `双膜模型假定界面瞬时局部平衡 $C_{o,i}=D_M C_{a,i}$、线性浓度驱动力、固定 D：` | theory/09-kinetics-transport.md:23 | 1 | UNVERIFIED |
| 321 | `C_{o,i}=D_M C_{a,i}` | theory/09-kinetics-transport.md:23 | 1 | UNVERIFIED |
| 322 | `$$J=k_a(C_{a,b}-C_{a,i})=k_o(C_{o,i}-C_{o,b})=K_a(C_{a,b}-C_{o,b}/D_M),$$` | theory/09-kinetics-transport.md:25 | 1 | UNVERIFIED |
| 323 | `J=k_a(C_{a,b}-C_{a,i})=k_o(C_{o,i}-C_{o,b})=K_a(C_{a,b}-C_{o,b}/D_M),` | theory/09-kinetics-transport.md:25 | 1 | UNVERIFIED |
| 324 | `$$1/K_a=1/k_a+1/(D_M k_o).$$` | theory/09-kinetics-transport.md:27 | 1 | UNVERIFIED |
| 325 | `1/K_a=1/k_a+1/(D_M k_o).` | theory/09-kinetics-transport.md:27 | 1 | UNVERIFIED |
| 326 | `固定相体积及界面面积 A，$V_a\dot C_a=-AJ$，$V_o\dot C_o=AJ$，得` | theory/09-kinetics-transport.md:33 | 1 | UNVERIFIED |
| 327 | `V_a\dot C_a=-AJ` | theory/09-kinetics-transport.md:33 | 1 | UNVERIFIED |
| 328 | `V_o\dot C_o=AJ` | theory/09-kinetics-transport.md:33 | 1 | UNVERIFIED |
| 329 | `$$C_a(t)-C_{a,eq}=(C_a(0)-C_{a,eq})e^{-t/\tau},\quad \tau^{-1}=AK_a(1/V_a+1/(D_MV_o)).$$` | theory/09-kinetics-transport.md:35 | 1 | UNVERIFIED |
| 330 | `C_a(t)-C_{a,eq}=(C_a(0)-C_{a,eq})e^{-t/\tau},\quad \tau^{-1}=AK_a(1/V_a+1/(D_MV_o)).` | theory/09-kinetics-transport.md:35 | 1 | UNVERIFIED |
| 331 | `若最初有机相为空且模型适用，$e(t)=e_{eq}(1-e^{-t/\tau})$。t=3τ 时约达到平衡转移量的95%，不是所有实验的固定平衡时间。搅拌改变面积及传质系数；用时间曲线、转速、...` | theory/09-kinetics-transport.md:37 | 1 | UNVERIFIED |
| 332 | `e(t)=e_{eq}(1-e^{-t/\tau})` | theory/09-kinetics-transport.md:37 | 1 | UNVERIFIED |
| 333 | `$$Re=\rho UL/\eta,\quad Sc=\eta/(\rho D_{diff}),\quad Sh=kL/D_{diff},\quad Da=k_{rxn}L^2/D_{diff}.$$` | theory/09-kinetics-transport.md:41 | 1 | UNVERIFIED |
| 334 | `Re=\rho UL/\eta,\quad Sc=\eta/(\rho D_{diff}),\quad Sh=kL/D_{diff},\quad Da=k_{rxn}L^2/D_{diff}.` | theory/09-kinetics-transport.md:41 | 1 | UNVERIFIED |
| 335 | `设水相载体流量 F、有机载体流量 S（同一摩尔/质量或体积基准），稀溶质线性平衡 $y=Kx$，x、y 为与流量基准一致的溶质浓度或比值。萃取因子 $\mathcal E=KS/F$。N 个理想...` | theory/10-process.md:7 | 1 | UNVERIFIED |
| 336 | `y=Kx` | theory/10-process.md:7 | 1 | UNVERIFIED |
| 337 | `\mathcal E=KS/F` | theory/10-process.md:7 | 1 | UNVERIFIED |
| 338 | `$$\frac{x_{out}}{x_{in}}=\frac{1}{1+\mathcal E+\cdots+\mathcal E^N}=\frac{\mathcal E-1}{\mathcal ...` | theory/10-process.md:9 | 1 | UNVERIFIED |
| 339 | `\frac{x_{out}}{x_{in}}=\frac{1}{1+\mathcal E+\cdots+\mathcal E^N}=\frac{\mathcal E-1}{\mathcal E^...` | theory/10-process.md:9 | 1 | UNVERIFIED |
| 340 | `$\mathcal E=1$ 时极限 $1/(N+1)$。与错流公式不同；高负载、酸耗、非线性等温线、相体积变化需逐级数值求解。` | theory/10-process.md:11 | 1 | UNVERIFIED |
| 341 | `\mathcal E=1` | theory/10-process.md:11 | 1 | UNVERIFIED |
| 342 | `1/(N+1)` | theory/10-process.md:11 | 1 | UNVERIFIED |
| 343 | `导出方式：第 j 级守恒 $F x_{j-1}+S y_{j+1}=F x_j+S y_j$，$y_j=K x_j$，边界 $x_0=x_{in}, y_{N+1}=0$；相邻浓度差构成几何序列。` | theory/10-process.md:13 | 1 | UNVERIFIED |
| 344 | `F x_{j-1}+S y_{j+1}=F x_j+S y_j` | theory/10-process.md:13 | 1 | UNVERIFIED |
| 345 | `y_j=K x_j` | theory/10-process.md:13 | 1 | UNVERIFIED |
| 346 | `x_0=x_{in}, y_{N+1}=0` | theory/10-process.md:13 | 1 | UNVERIFIED |
| 347 | `初始金属在有机相，反萃条件下 $D_{strip}=C_o/C_a$，$r=V_o/V_a$，则水相反萃分数 $e_{strip}=1/(1+D_{strip}r)$。独立后续步骤、无再循环时 ...` | theory/10-process.md:17 | 1 | UNVERIFIED |
| 348 | `D_{strip}=C_o/C_a` | theory/10-process.md:17 | 1 | UNVERIFIED |
| 349 | `r=V_o/V_a` | theory/10-process.md:17 | 1 | UNVERIFIED |
| 350 | `e_{strip}=1/(1+D_{strip}r)` | theory/10-process.md:17 | 1 | UNVERIFIED |
| 351 | `R_{total}=e_{extract}e_{scrub,retained}e_{strip}e_{recovery}` | theory/10-process.md:17 | 1 | UNVERIFIED |
| 352 | `单位金属萃取剂净耗 $m_{loss}/m_{product}$；理论酸耗与质子计量相关 $n_{H^+}=\nu_H n_M$（按反应方向区分产酸、耗酸），实际还含中和及副反应。高 D 但 D...` | theory/10-process.md:19 | 1 | UNVERIFIED |
| 353 | `m_{loss}/m_{product}` | theory/10-process.md:19 | 1 | UNVERIFIED |
| 354 | `n_{H^+}=\nu_H n_M` | theory/10-process.md:19 | 1 | UNVERIFIED |
| 355 | `实验负载量 $q=n_{M,o}/V_o$（mol/L）或 $n_M/n_L$（无量纲），不得混用。Langmuir 型经验式 $q=q_{max}Kc/(1+Kc)$ 只在定义的位点和条件下适...` | theory/10-process.md:23 | 1 | UNVERIFIED |
| 356 | `q=n_{M,o}/V_o` | theory/10-process.md:23 | 1 | UNVERIFIED |
| 357 | `n_M/n_L` | theory/10-process.md:23 | 1 | UNVERIFIED |
| 358 | `q=q_{max}Kc/(1+Kc)` | theory/10-process.md:23 | 1 | UNVERIFIED |
| 359 | `q_i=q_{max}K_i c_i/(1+\sum_jK_jc_j)` | theory/10-process.md:23 | 1 | UNVERIFIED |
| 360 | `$$G_{mix}=RT\sum_i n_i\ln x_i+nG^E.$$` | theory/10-process.md:27 | 1 | UNVERIFIED |
| 361 | `G_{mix}=RT\sum_i n_i\ln x_i+nG^E.` | theory/10-process.md:27 | 1 | UNVERIFIED |
| 362 | `二元体系摩尔混合自由能 $g(x)$，局部稳定要求 $g''(x)>0$；$g''=0$ 为旋节线（spinodal）边界，$g''<0$ 时对小涨落不稳定。两相共存需共同切线（两组分化学势同时...` | theory/10-process.md:29 | 1 | UNVERIFIED |
| 363 | `g(x)` | theory/10-process.md:29 | 1 | UNVERIFIED |
| 364 | `g''(x)>0` | theory/10-process.md:29 | 1 | UNVERIFIED |
| 365 | `g''=0` | theory/10-process.md:29 | 1 | UNVERIFIED |
| 366 | `g''<0` | theory/10-process.md:29 | 1 | UNVERIFIED |
| 367 | `g/RT=x\ln x+(1-x)\ln(1-x)+\chi x(1-x)` | theory/10-process.md:29 | 1 | UNVERIFIED |
| 368 | `1/x+1/(1-x)-2\chi` | theory/10-process.md:29 | 1 | UNVERIFIED |
| 369 | `质量强度 $PMI=m_{inputs}/m_{product}$，E-factor $=m_{waste}/m_{product}$；仅当边界一致、所有输入计入且除产品外全为废物时 PMI=E...` | theory/10-process.md:33 | 1 | UNVERIFIED |
| 370 | `PMI=m_{inputs}/m_{product}` | theory/10-process.md:33 | 1 | UNVERIFIED |
| 371 | `=m_{waste}/m_{product}` | theory/10-process.md:33 | 1 | UNVERIFIED |
| 372 | `\sum_j W_j/m_{product}` | theory/10-process.md:33 | 1 | UNVERIFIED |
| 373 | `\sum c_im_i/m_{product}` | theory/10-process.md:33 | 1 | UNVERIFIED |
| 374 | `若 $y=f(\mathbf x)$，小误差近似 $\mathrm{Var}(y)\approx\nabla f^T\Sigma\nabla f$。特别是 $D=C_o/C_a$：` | theory/11-statistics-uncertainty.md:7 | 1 | UNVERIFIED |
| 375 | `y=f(\mathbf x)` | theory/11-statistics-uncertainty.md:7 | 1 | UNVERIFIED |
| 376 | `\mathrm{Var}(y)\approx\nabla f^T\Sigma\nabla f` | theory/11-statistics-uncertainty.md:7 | 1 | UNVERIFIED |
| 377 | `D=C_o/C_a` | theory/11-statistics-uncertainty.md:7 | 1 | UNVERIFIED |
| 378 | `$$\mathrm{Var}(\log_{10}D)\approx\frac1{(\ln10)^2}\left[\frac{\sigma_o^2}{C_o^2}+\frac{\sigma_a^2...` | theory/11-statistics-uncertainty.md:9 | 1 | UNVERIFIED |
| 379 | `\mathrm{Var}(\log_{10}D)\approx\frac1{(\ln10)^2}\left[\frac{\sigma_o^2}{C_o^2}+\frac{\sigma_a^2}{...` | theory/11-statistics-uncertainty.md:9 | 1 | UNVERIFIED |
| 380 | `令 $x_A=\log D_A,x_B=\log D_B$，$s=x_A-x_B$：` | theory/11-statistics-uncertainty.md:15 | 1 | UNVERIFIED |
| 381 | `x_A=\log D_A,x_B=\log D_B` | theory/11-statistics-uncertainty.md:15 | 1 | UNVERIFIED |
| 382 | `s=x_A-x_B` | theory/11-statistics-uncertainty.md:15 | 1 | UNVERIFIED |
| 383 | `$$\sigma_s^2=\sigma_A^2+\sigma_B^2-2\mathrm{Cov}(x_A,x_B).$$` | theory/11-statistics-uncertainty.md:17 | 1 | UNVERIFIED |
| 384 | `\sigma_s^2=\sigma_A^2+\sigma_B^2-2\mathrm{Cov}(x_A,x_B).` | theory/11-statistics-uncertainty.md:17 | 1 | UNVERIFIED |
| 385 | `共同实验误差可能部分抵消，也可能增加。示例 σ_A=σ_B=0.2，相关系数0.5 时 σ_s=0.2；独立时约0.283。对应自由能误差在简化交换模型下为 $RT\ln10\,\sigma_s...` | theory/11-statistics-uncertainty.md:19 | 1 | UNVERIFIED |
| 386 | `RT\ln10\,\sigma_s` | theory/11-statistics-uncertainty.md:19 | 1 | UNVERIFIED |
| 387 | `独立同分布重复的样本均值 $\bar x=n^{-1}\sum x_i$，$s^2=\sum(x_i-\bar x)^2/(n-1)$，$SE=s/\sqrt n$；正态近似或正态独立条件下的 ...` | theory/11-statistics-uncertainty.md:23 | 1 | UNVERIFIED |
| 388 | `\bar x=n^{-1}\sum x_i` | theory/11-statistics-uncertainty.md:23 | 1 | UNVERIFIED |
| 389 | `s^2=\sum(x_i-\bar x)^2/(n-1)` | theory/11-statistics-uncertainty.md:23 | 1 | UNVERIFIED |
| 390 | `SE=s/\sqrt n` | theory/11-statistics-uncertainty.md:23 | 1 | UNVERIFIED |
| 391 | `\bar x\pm t_{1-\alpha/2,n-1}SE` | theory/11-statistics-uncertainty.md:23 | 1 | UNVERIFIED |
| 392 | `若 $C_a<L_a$、$C_o$ 已测，则 $D>C_o/L_a$（忽略 C_o 误差时），是下界，不是精确值。若 $C_o<L_o$，则 D 有上界。对选择性区间 $x_A\in[l_A,u...` | theory/11-statistics-uncertainty.md:27 | 1 | UNVERIFIED |
| 393 | `C_a<L_a` | theory/11-statistics-uncertainty.md:27 | 1 | UNVERIFIED |
| 394 | `C_o` | theory/11-statistics-uncertainty.md:27 | 1 | UNVERIFIED |
| 395 | `D>C_o/L_a` | theory/11-statistics-uncertainty.md:27 | 1 | UNVERIFIED |
| 396 | `C_o<L_o` | theory/11-statistics-uncertainty.md:27 | 1 | UNVERIFIED |
| 397 | `x_A\in[l_A,u_A],x_B\in[l_B,u_B]` | theory/11-statistics-uncertainty.md:27 | 1 | UNVERIFIED |
| 398 | `s\in[l_A-u_B,u_A-l_B]` | theory/11-statistics-uncertainty.md:27 | 1 | UNVERIFIED |
| 399 | `$$MAE=\frac1n\sum\|y_i-\hat y_i\|,\quad RMSE=\sqrt{\frac1n\sum(y_i-\hat y_i)^2},\quad R^2=1-\frac...` | theory/11-statistics-uncertainty.md:31 | 1 | UNVERIFIED |
| 400 | `MAE=\frac1n\sum\|y_i-\hat y_i\|,\quad RMSE=\sqrt{\frac1n\sum(y_i-\hat y_i)^2},\quad R^2=1-\frac{\...` | theory/11-statistics-uncertainty.md:31 | 1 | UNVERIFIED |
| 401 | `Kendall τ_b：$\tau_b=(C-D)/\sqrt{(C+D+T_x)(C+D+T_y)}$，C/D 为一致/反向对数，T_x/T_y 为仅一侧并列的对数；两侧均并列不计。分母为0时...` | theory/11-statistics-uncertainty.md:37 | 1 | UNVERIFIED |
| 402 | `\tau_b=(C-D)/\sqrt{(C+D+T_x)(C+D+T_y)}` | theory/11-statistics-uncertainty.md:37 | 1 | UNVERIFIED |
| 403 | `=\|S_k^{pred}\cap S_k^{true}\|/k` | theory/11-statistics-uncertainty.md:37 | 1 | UNVERIFIED |
| 404 | `选单一候选的 regret（越大越好指标）$r=\max_{i\in P}y_i-y_{\hat i}$；Top-k best-found regret $=\max_{P}y-\max_{S_...` | theory/11-statistics-uncertainty.md:39 | 1 | UNVERIFIED |
| 405 | `r=\max_{i\in P}y_i-y_{\hat i}` | theory/11-statistics-uncertainty.md:39 | 1 | UNVERIFIED |
| 406 | `=\max_{P}y-\max_{S_k^{pred}}y` | theory/11-statistics-uncertainty.md:39 | 1 | UNVERIFIED |
| 407 | `Split conformal：训练集拟合模型，独立校准集残差 $r_i=\|y_i-\hat y_i\|$，取第 $\lceil(n_{cal}+1)(1-\alpha)\rceil$ 小的残...` | theory/11-statistics-uncertainty.md:43 | 1 | UNVERIFIED |
| 408 | `r_i=\|y_i-\hat y_i\|` | theory/11-statistics-uncertainty.md:43 | 1 | UNVERIFIED |
| 409 | `\lceil(n_{cal}+1)(1-\alpha)\rceil` | theory/11-statistics-uncertainty.md:43 | 1 | UNVERIFIED |
| 410 | `[\hat y-q,\hat y+q]` | theory/11-statistics-uncertainty.md:43 | 1 | UNVERIFIED |
| 411 | `n^{-1}\sum\mathbf1(y_i\in I_i)` | theory/11-statistics-uncertainty.md:43 | 1 | UNVERIFIED |
| 412 | `同条件下 $s_{AB}=y_A-y_B$，$s_{BA}=-s_{AB}$，$s_{AB}+s_{BC}=s_{AC}$；这里 y=logD，循环恒等式必须对应相同竞争实验条件。直接预测 s ...` | theory/12-screening-active-learning.md:7 | 1 | UNVERIFIED |
| 413 | `s_{AB}=y_A-y_B` | theory/12-screening-active-learning.md:7 | 1 | UNVERIFIED |
| 414 | `s_{BA}=-s_{AB}` | theory/12-screening-active-learning.md:7 | 1 | UNVERIFIED |
| 415 | `s_{AB}+s_{BC}=s_{AC}` | theory/12-screening-active-learning.md:7 | 1 | UNVERIFIED |
| 416 | `f(A,B)-f(B,A)` | theory/12-screening-active-learning.md:7 | 1 | UNVERIFIED |
| 417 | `设计层级：条件模型 $y=f(metal,ligand,condition)$，再预测配对；物理模型 $y=y_{phys}+\delta_{ML}$；物理模型仅在独立证据或训练内拟合下使用。拟...` | theory/12-screening-active-learning.md:9 | 1 | UNVERIFIED |
| 418 | `y=f(metal,ligand,condition)` | theory/12-screening-active-learning.md:9 | 1 | UNVERIFIED |
| 419 | `y=y_{phys}+\delta_{ML}` | theory/12-screening-active-learning.md:9 | 1 | UNVERIFIED |
| 420 | `y=b+\nu_H pH+n\log a_L` | theory/12-screening-active-learning.md:9 | 1 | UNVERIFIED |
| 421 | `示例 Ridge：$\min_w\sum_i(y_i-x_i^Tw)^2+\lambda\\|w\\|_2^2$，特征缩放与 λ 在训练内确定。若有测量方差可用 $\sum_i(y_i-\hat...` | theory/12-screening-active-learning.md:13 | 1 | UNVERIFIED |
| 422 | `\min_w\sum_i(y_i-x_i^Tw)^2+\lambda\\|w\\|_2^2` | theory/12-screening-active-learning.md:13 | 1 | UNVERIFIED |
| 423 | `\sum_i(y_i-\hat y_i)^2/\sigma_i^2` | theory/12-screening-active-learning.md:13 | 1 | UNVERIFIED |
| 424 | `y_{ij}=f(x_{ij})+b_j+\epsilon_{ij}` | theory/12-screening-active-learning.md:13 | 1 | UNVERIFIED |
| 425 | `假设零均值 GP，核矩阵 K 与独立观测噪声 $\sigma_n^2I$，预测潜函数：` | theory/12-screening-active-learning.md:17 | 1 | UNVERIFIED |
| 426 | `\sigma_n^2I` | theory/12-screening-active-learning.md:17 | 1 | UNVERIFIED |
| 427 | `$$\mu_*=k_*^T(K+\sigma_n^2I)^{-1}y,\quad v_*=k_{**}-k_*^T(K+\sigma_n^2I)^{-1}k_*.$$` | theory/12-screening-active-learning.md:19 | 1 | UNVERIFIED |
| 428 | `\mu_*=k_*^T(K+\sigma_n^2I)^{-1}y,\quad v_*=k_{**}-k_*^T(K+\sigma_n^2I)^{-1}k_*.` | theory/12-screening-active-learning.md:19 | 1 | UNVERIFIED |
| 429 | `预测新观测还需加观测噪声；实际用 Cholesky 求解避免显式逆。RBF 核 $k(x,x')=\sigma_f^2\exp[-\\|x-x'\\|^2/(2\ell^2)]$，结构指纹可用适...` | theory/12-screening-active-learning.md:21 | 1 | UNVERIFIED |
| 430 | `k(x,x')=\sigma_f^2\exp[-\\|x-x'\\|^2/(2\ell^2)]` | theory/12-screening-active-learning.md:21 | 1 | UNVERIFIED |
| 431 | `最大化任务：UCB $a(x)=\mu(x)+\kappa\sigma(x)$。Expected improvement 对高斯预测：` | theory/12-screening-active-learning.md:25 | 1 | UNVERIFIED |
| 432 | `a(x)=\mu(x)+\kappa\sigma(x)` | theory/12-screening-active-learning.md:25 | 1 | UNVERIFIED |
| 433 | `$$EI=(\mu-f_{best}-\xi)\Phi(z)+\sigma\phi(z),\quad z=(\mu-f_{best}-\xi)/\sigma.$$` | theory/12-screening-active-learning.md:27 | 1 | UNVERIFIED |
| 434 | `EI=(\mu-f_{best}-\xi)\Phi(z)+\sigma\phi(z),\quad z=(\mu-f_{best}-\xi)/\sigma.` | theory/12-screening-active-learning.md:27 | 1 | UNVERIFIED |
| 435 | `$\sigma>0$ 时成立；为零时取 $\max(\mu-f_{best}-\xi,0)$。Φ/φ 为标准正态 CDF/PDF；噪声标签的 f_best 选择需审计。可探索 $EI/cost$...` | theory/12-screening-active-learning.md:29 | 1 | UNVERIFIED |
| 436 | `\sigma>0` | theory/12-screening-active-learning.md:29 | 1 | UNVERIFIED |
| 437 | `\max(\mu-f_{best}-\xi,0)` | theory/12-screening-active-learning.md:29 | 1 | UNVERIFIED |
| 438 | `EI/cost` | theory/12-screening-active-learning.md:29 | 1 | UNVERIFIED |
| 439 | `若所有指标已变换为越大越好，候选 x 支配 y 当且仅当所有 $f_j(x)\ge f_j(y)$ 且至少一项严格更大。Pareto 集无内部支配，但依赖候选池与不确定性。不要将缺失反萃/毒性指...` | theory/12-screening-active-learning.md:33 | 1 | UNVERIFIED |
| 440 | `f_j(x)\ge f_j(y)` | theory/12-screening-active-learning.md:33 | 1 | UNVERIFIED |
| 441 | `D_A\ge D_{min},D_{strip}\le D_{max}` | theory/12-screening-active-learning.md:33 | 1 | UNVERIFIED |
| 442 | `若预测 s 正态、阈值 s0，则 $P(s\ge s_0)=1-\Phi((s_0-\mu_s)/\sigma_s)$。两个约束同时满足的概率一般不等于边际概率乘积；应使用联合分布或保守界。对于...` | theory/12-screening-active-learning.md:35 | 1 | UNVERIFIED |
| 443 | `P(s\ge s_0)=1-\Phi((s_0-\mu_s)/\sigma_s)` | theory/12-screening-active-learning.md:35 | 1 | UNVERIFIED |
| 444 | `$$y_H(x)=\rho y_L(x)+\delta(x)$$` | theory/12-screening-active-learning.md:39 | 1 | UNVERIFIED |
| 445 | `y_H(x)=\rho y_L(x)+\delta(x)` | theory/12-screening-active-learning.md:39 | 1 | UNVERIFIED |
| 446 | `假设 logD_A=−4+2pH，logD_B=−6+3pH（不同有效斜率仅为示例）。则 $s_{A/B}=2-pH$。pH=1、2、3 时 s=1、0、−1，选择性 α=10、1、0.1。交点...` | theory/WORKED_EXAMPLES.md:11 | 1 | UNVERIFIED |
| 447 | `s_{A/B}=2-pH` | theory/WORKED_EXAMPLES.md:11 | 1 | UNVERIFIED |
| 448 | `s=0` | theory/WORKED_EXAMPLES.md:11 | 1 | UNVERIFIED |

---

## Notes

1. **169/448 是此前漏统计**: Previous FORMULA_AUDIT.md only listed 169 formulas, while _formulas_merged.json contains 448 unique formulas.
2. **UNVERIFIED status**: All formulas are marked UNVERIFIED because sympy is not installed in this environment.
3. **Duplicates**: Some formulas appear in both auditor and lead sources with/without $$ delimiters. All duplicates are listed with their occurrence count.
4. **No numerical verification**: Formula correctness has not been validated (no unit tests, no symbolic verification).
5. **Formula types**: Most formulas are LaTeX math expressions, either inline ($...$) or block ($$...$$).

## Generation Info
- Source: `_formulas_merged.json` (448 entries, 448 unique)
- Script: `scripts/rebuild_formula_audit.py`
- Date: 2026-11-30
