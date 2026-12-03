# Lead 记录：成员写入路径混淆（2026-12-03）

## 现象

包内存在**三个** `staging` 目录，成员会写错：

| 路径 | 用途 | 谁写过 |
|---|---|---|
| `DGA_Hypothesis_Pack_v6/staging/` | **顶层，包自带的旧目录** | `ident`（15:21）、`tab`（15:02） |
| `DGA_Hypothesis_Pack_v6/agent_team/staging/` | **我要求成员写的位置** | 大多数成员 |
| `DGA_Hypothesis_Pack_v6/web_extension_v5/` | 数据，不是 staging | — |

## 实测证据（15:22 检查）

**顶层 `staging/`：**
```
staging/ident/all_ligand_names_found.csv     6856 B  15:05:24
staging/ident/ether_isomer_search.csv         642 B  15:21:38   ← 我要的文件，写错地方
staging/ident/identity_conflicts.csv          288 B  15:21:38   ← 我要的文件，写错地方
staging/ident/LI_LII_verification.md         5319 B  15:04:43
staging/tab/mowafy2014_conditions.csv        1057 B  15:02:08
staging/tab/mowafy2014_verification.csv      2203 B  15:01:54
staging/tab/notes.md                         2451 B  15:02:29
```

**对比 `agent_team/staging/tab/`**（我审的位置）：
```
agent_team/staging/tab/mowafy2014_conditions.csv   1967 B  ← 比顶层版本大，内容更全
agent_team/staging/tab/mowafy2014_verification.csv 10709 B ← 比顶层版本大 5 倍
agent_team/staging/tab/notes.md                     803 B
```

**⇒ 两处都有文件，但内容不同。`agent_team/staging/` 的版本更完整（tab 的 verification 是 10709 B vs 2203 B）。**

## 我的判断

1. **顶层的 `staging/` 可能是包自带的模板目录**（含示例或早期产出）
2. **成员在「写文件」时用了相对路径 `staging/xxx/`，解析到了顶层**，而不是我简报里写的绝对路径
3. **`ident` 的 `LI_LII_verification.md` 在顶层是 5319 B，在 `agent_team/staging/ident/` 是 1051 B** —— 顶层版本更大，说明**顶层的可能是它完整的原始产出，而 `agent_team/` 下的是另一版**

## 处理

**不删任何文件**（避免破坏包结构）。改为：

1. **以 `agent_team/staging/` 为唯一审议位置**
2. 对写在顶层的文件，**比对内容后决定采用哪版**，并在报告里说明
3. 在 `FINAL_REPORT.md` 里记录这个路径混淆问题

## 教训

**我给成员的简报里写的是相对路径 `agent_team/staging/lit/`，但成员的工作目录可能是包根**
⇒ **以后派任务必须写绝对路径。**

这条应写进团队纪律。
