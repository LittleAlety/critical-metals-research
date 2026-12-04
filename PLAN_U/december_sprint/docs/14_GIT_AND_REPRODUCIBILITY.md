# 14 — Git、哈希与可复现运行规范

## 分支策略
- 从已确认的最新研究分支创建 `plan-u-december-sprint`。
- 不直接在main上开发，不自动合并。
- 每个工作包一个或多个小commit，commit message含U编号。
- 只有独立审计通过后才开PR。
- 原始文献文件进入只读目录；任何替换都新增版本并记录原因。

## 每次运行必须保存
- Git commit SHA；
- Python和依赖版本；
- OS/CPU信息；
- 输入文件SHA256 manifest；
- 配置文件SHA256；
- 随机种子；
- 运行命令；
- stdout/stderr日志；
- 输出文件SHA256；
- 执行人和复核人。

## 可复现命令
```bash
python -m pip install -e ".[dev]"
pytest -q
ruff check src scripts tests
python scripts/hash_manifest.py --root data --output outputs/data.sha256
python scripts/validate_tables.py --data-dir data/processed
```

## 独立复算
审计员应在干净环境clone对应commit，按README安装依赖，运行相同命令。不得从拟合者缓存读取最终数值。若结果不同，先定位依赖、输入哈希、随机种子、并行非确定性和浮点差异。

## 数据版本
- 原始文件名包含来源和版本，不覆盖。
- 数据修订写入新的版本号。
- manifest记录路径、大小、SHA256。
- 任何派生文件必须记录输入record_id和公式。
- 图读文件保留提取者原始输出和复核输出。

## 研究状态
`planned`、`in_progress`、`blocked`、`completed_pass`、`completed_fail`、`not_testable`。
`completed_fail`是有效研究结果，不得伪装成未完成。
