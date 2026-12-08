# PLAN U 3.2 执行包

**Differential Thermodynamics and Collective Response Theory**｜稀土萃取差分热力学与集体响应理论

仓库：`LittleAlety/critical-metals-research`。历史参考提交：`3a71d24`（启动时重新核实默认分支；不强制回退）。本包是下一阶段的执行方案和参考工具，不是已完成的科研结果。

## 使用方法

1. 将本包解压到仓库内新目录（推荐 `prompts/PLAN_U_3_2/`），保留相对目录结构。不要覆盖历史文件。
2. 将 `MASTER_PROMPT.md` 完整交给 Lead。Lead 首先读取 `README.md`、`protocols/`、`agents/`，检查最新仓库状态和工作包编号是否冲突。
3. Lead 冻结基线，在独立工作分支或隔离 worktree 执行。除 Lead 外，所有 Agent（含 Reviewer）按用户要求使用 AICLUB DeepSeek V4.1 Flash；不可用时如实报告。
4. 本包的 `reference/` 与 `tests/` 提供独立的数学参考实现及合成例验证；不得将其输出当作真实实验结果。

## 文件导航

- `MASTER_PROMPT.md`：长期执行总指令与依赖关系。
- `agents/`：六个工作包 U059–U064，以及独立 Reviewer 的任务说明。
- `protocols/ACCEPTANCE.md`：工作包验收门禁与状态管理。
- `protocols/MATH_CORRECTIONS.md`：U3.1 的关键修订和反例。
- `protocols/DATA_AND_COMPUTE.md`：来源、计算、HPC、盲验证与版权规范。
- `templates/`：数据、参数、作业、门禁、决策和证据登记的空模板。
- `reference/u32_reference.py`、`tests/test_reference.py`：数学参考实现和合成例测试（Python 3 + NumPy）。
- `PACKAGE_SHA256SUMS`：包内文件完整性清单（不含自身）。

运行参考测试（在本包根目录）：

```bash
python -m unittest discover -s tests -v
```

本包不包含第三方 PDF、密钥、真实实验数据或已有仓库代码副本；不自动推送 GitHub、不提交 HPC 作业。执行权限仅在 Lead 的环境已有授权且实际可用时生效。
