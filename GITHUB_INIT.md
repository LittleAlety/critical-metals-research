# 新 GitHub 仓库初始化建议（未执行）

建议仓库名 critical-metals-research 或 critical-metals-research-observatory，独立于 dsh-team-conductor。先在 Windows 解压本包并核对 README。由用户自行选择 public/private、许可证与是否推送。数据、论文及软件的许可证各自独立；不要默认整仓所有内容都可按同一许可证再分发。

可手工执行（确认当前目录是新项目、尚未存在其他 git 仓库后）：
```powershell
git init -b main
git status
git add README.md RESEARCH_SCOPE.md knowledge references datasets standards planning agents templates PROJECT_STATE.md EVIDENCE_LEDGER.md DECISIONS.md CHANGELOG.md GLOSSARY.md GITHUB_INIT.md .gitignore
git diff --cached --stat
git commit -m "docs: seed critical metals research knowledge base"
```

在 GitHub 创建空仓库后，用户可按其页面提供的真实 remote URL 配置 remote 并 push。不要推送凭证、未经许可数据、模型日志、侧车文件或第三方论文全文。默认 .gitignore 忽略 raw/processed 及运行产物，确需共享经审计的派生数据时显式处理许可与文件范围。
