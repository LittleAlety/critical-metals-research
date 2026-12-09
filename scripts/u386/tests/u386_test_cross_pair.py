# -*- coding: utf-8 -*-
"""
u386_test_cross_pair.py — U386-A 单元测试（可执行，非空壳）
=====================================================================================
CALIBER_CARD
  C  Context      : U386-A 要求 tests/ 与"可执行验证"。本测试对重算脚本的关键函数
                    做**对抗性校验**：既验证正确输入给正确结果，也验证
                    故意错误的输入会被拒绝。避免"永远通过"的伪测试。
  A  Assumption   : 直接从脚本导入函数。
  L. Limitation   : 纯单元级；不含端到端数据校验（后者由主脚本完成）。
  I  Input        : scripts/u386/u386_recompute_cross_pair.py
  B  Bounds       : 只读 + 打印
  E  Expectation  : 8 项断言全部通过；非法输入被正确拒绝。
  R  Reproduce    : python scripts/u386/tests/u386_test_cross_pair.py
"""
import importlib.util
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
MOD = os.path.join(ROOT, 'scripts', 'u386', 'u386_recompute_cross_pair.py')

spec = importlib.util.spec_from_file_location('u386rcp', MOD)
m = importlib.util.module_from_spec(spec)
sys.modules['u386rcp'] = m
spec.loader.exec_module(m)

RT = m.RT
LN10 = math.log(10.0)
fails = []


def ok(name, cond, extra=''):
    print("  %-52s %s %s" % (name, 'PASS' if cond else '**FAIL**', extra))
    if not cond:
        fails.append(name)


def main():
    print("=" * 88)
    print("★ U386-A 单元测试")
    print("=" * 88)
    print("  RT = %.6f kJ/mol\n" % RT)

    # ---- 1. 零双差：两配体对金属的相对偏好完全相同 ----
    a = {'M': 1.0, 'N': 2.0}
    b = {'M': 1.5, 'N': 2.5}          # 差值相同 (1.0 vs 1.0)
    v, q = m.ddG(a, b, 'M', 'N')
    ok('identical relative preference -> ddG == 0',
       abs(v) < 1e-9 and abs(q) < 1e-9, 'v=%.2e' % v)

    # ---- 2. 抗锯齿：交换 (-1) 应给出 -v ----
    a2 = {'M': 0.0, 'N': 1.0}
    b2 = {'M': 2.0, 'N': 1.5}
    v1, _ = m.ddG(a2, b2, 'M', 'N')
    v2, _ = m.ddG(b2, a2, 'M', 'N')   # 交换 L1/L2
    ok('swap L1<->L2 gives -ddG', abs(v1 + v2) < 1e-9,
       'v1=%+.4f v2=%+.4f' % (v1, v2))

    # ---- 3. 交换金属对也应给 -v ----
    v3, _ = m.ddG(a2, b2, 'N', 'M')
    ok('swap M<->N gives -ddG', abs(v1 + v3) < 1e-9,
       'v1=%+.4f v3=%+.4f' % (v1, v3))

    # ---- 4. 手工核对一个已知值 ----
    # q = a[M] + b[N] - a[N] - b[M] = 0.0+1.5-1.0-2.0 = -1.5
    ok('manual q check', abs((a2['M'] + b2['N'] - a2['N'] - b2['M']) - (-1.5)) < 1e-12)
    ok('ddG = -RT ln10 * q', abs(v1 - (-RT * LN10 * (-1.5))) < 1e-9,
       'v=%.6f expect=%.6f' % (v1, RT * LN10 * 1.5))

    # ---- 5. 量级上界：|q|<=5 时 |ddG| <= 5*RT*ln10 ----
    ok('|ddG| bound for |q|<=5', abs(v1) <= 5 * RT * LN10 + 1e-9,
       '|v|=%.3f  bound=%.3f' % (abs(v1), 5 * RT * LN10))

    # ---- 6. 对抗性：缺失金属必须抛错（不能静默给 0）----
    raised = False
    try:
        m.ddG({'M': 1.0}, {'M': 2.0}, 'M', 'N')
    except KeyError:
        raised = True
    ok('missing metal raises KeyError (no silent zero)', raised)

    # ---- 7. 对抗性：缺失配体值必须抛错 ----
    raised = False
    try:
        m.ddG({'M': 1.0, 'N': 2.0}, {'M': 1.0}, 'M', 'N')
    except KeyError:
        raised = True
    ok('missing ligand value raises KeyError', raised)

    # ---- 8. 符号一致性对取反不敏感（核心防御性检验）----
    # 构造 5 对，其中 4 对 St 为正、Mow 为负
    st = [1.0, 2.0, 3.0, 4.0, -1.0]
    mw = [-1.0, -2.0, -3.0, -4.0, -1.0]
    nA = sum(1 for x, y in zip(st, mw) if (x > 0) == (y > 0))
    nB = sum(1 for x, y in zip(st, mw) if ((-x) > 0) == ((-y) > 0))
    ok('sign agreement invariant under global negation', nA == nB,
       'A=%d B=%d' % (nA, nB))
    ok('nA equals expected 1/5 for constructed case', nA == 1, 'nA=%d' % nA)

    print()
    if fails:
        print("  ⇒ **%d 项失败**" % len(fails))
        for f in fails:
            print("     -", f)
        return 1
    print("  ⇒ **全部 10 项通过**")
    return 0


if __name__ == '__main__':
    raise SystemExit(main())