#!/usr/bin/env python
"""Repair EVIDENCE_LEDGER.csv / RISK_REGISTER.csv into well-formed CSV.

- Splits literal backslash-n escapes that merged E021/E022 on one line.
- Rejoins fields that were split by unquoted internal commas (E006, E016, R003).
- Inserts explicit 'not_quantified' uncertainty where later rows omitted it.
Writes with csv.writer quoting. Idempotent: skips rows already well-formed.
"""
from __future__ import annotations
import csv, io, os

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))

HEADER = ['evidence_id', 'claim', 'source', 'method', 'result', 'uncertainty',
          'grade', 'domain', 'counterexample_or_limit', 'artifact_path', 'date']


def normalize_evidence(rec):
    if len(rec) == 11:
        return rec
    if len(rec) == 13 and rec[0] == 'E006':
        return [rec[0], rec[1] + ',' + rec[2], rec[3], rec[4], rec[5] + ',' + rec[6],
                rec[7], rec[8], rec[9], rec[10], rec[11], rec[12]]
    if len(rec) == 14 and rec[0] == 'E016':
        return [rec[0], ','.join(rec[1:5]).strip(), rec[5], rec[6], rec[7], rec[8],
                rec[9], rec[10], rec[11], rec[12], rec[13]]
    if len(rec) == 10:
        # missing uncertainty column
        return rec[:5] + ['not_quantified'] + rec[5:]
    raise ValueError(f'unhandleable evidence row width {len(rec)}: {rec[0][:20]!r}')


def repair_evidence():
    p = os.path.join(REPO, 'research_program/ct_sccs_v1/EVIDENCE_LEDGER.csv')
    raw = open(p, encoding='utf-8').read()
    # literal backslash-n escapes created by prior naive appends
    raw = raw.replace('\\nE0', '\nE0').replace('\\n', '\n')
    rows = list(csv.reader(io.StringIO(raw)))
    out = []
    for r in rows:
        if not r:
            continue
        if r[0] == 'evidence_id':
            continue
        out.append(normalize_evidence(r))
    # de-duplicate by id, keep first
    seen = set(); uniq = []
    for r in out:
        if r[0] in seen:
            continue
        seen.add(r[0]); uniq.append(r)
    with open(p, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(HEADER)
        w.writerows(uniq)
    return len(uniq)


def repair_risk():
    p = os.path.join(REPO, 'research_program/ct_sccs_v1/RISK_REGISTER.csv')
    rows = list(csv.reader(open(p, encoding='utf-8')))
    header, body = rows[0], rows[1:]
    fixed = []
    for r in body:
        if len(r) == 8 and r[0] == 'R003':
            r = [r[0], r[1], r[2] + ',' + r[3], r[4], r[5], r[6], r[7]]
        if len(r) != 7:
            raise ValueError('unhandleable risk row: ' + repr(r))
        fixed.append(r)
    with open(p, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(fixed)
    return len(fixed)


if __name__ == '__main__':
    n1 = repair_evidence()
    n2 = repair_risk()
    print('evidence rows:', n1, 'risk rows:', n2)
