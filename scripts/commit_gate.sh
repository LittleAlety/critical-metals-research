#!/usr/bin/env bash
# commit_gate.sh — 本项目提交前的**完整门禁**
# =============================================================
# 用途：把「提交前必须通过的检查」固化为一处，避免漏检。
# 用法：bash scripts/commit_gate.sh
# =============================================================
set -u
cd "$(dirname "$0")/.." || exit 2

PY="C:/Users/Little Alety/.dsh/dsh-runtimes/dsh-primary-runtime/dependencies/python/python.exe"
FAIL=0

echo "=============================================================="
echo " 提交门禁 (commit gate)"
echo "=============================================================="

run() {
  local name="$1"; shift
  echo ""
  echo "--- $name ---"
  if PYTHONIOENCODING=utf-8 "$PY" "$@" 2>&1 | tail -12; then
    :
  fi
  # 退出码需重新取（管道会吞掉）
  PYTHONIOENCODING=utf-8 "$PY" "$@" >/dev/null 2>&1
  local rc=$?
  if [ $rc -ne 0 ]; then
    echo "  ✘ $name 未通过（退出码 $rc）"
    FAIL=1
  else
    echo "  ✔ $name 通过"
  fi
}

# 1) 链接检查
run "链接检查" scripts/check_doc_links.py
# 2) 交叉引用一致性自检
run "一致性自检" scripts/selfcheck.py
# 3) 汇总表类别完整性与数量守恒（纪律第二十一条，DEC-1250/1252）
#    ★ 负向测试已覆盖三类错误：删掉类别行 / 改错数量 / 成员重复
run "汇总表守恒" scripts/check_summary_tables.py

echo ""
echo "=============================================================="
if [ $FAIL -eq 0 ]; then
  echo " 门禁通过 ⇒ 可以提交"
else
  echo " ★ 门禁未通过 ⇒ 不得提交，请先修复上述 FAIL"
fi
echo "=============================================================="
exit $FAIL
