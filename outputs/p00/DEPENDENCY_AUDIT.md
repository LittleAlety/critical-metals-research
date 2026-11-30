# Dependency Audit

## Environment

- Python: 3.12.14
- numpy: 2.3.5
- pandas: 3.0.1
- openpyxl: 3.1.5
- lxml: 6.1.3
- scipy: 1.18.1
- rdkit: 2026.09.2
- sklearn: 1.9.1
- sympy: NOT INSTALLED

## Import Analysis

Total Python files scanned: 134

### Imported modules (unique)

- ast: UNKNOWN
- base64: UNKNOWN
- collections: UNKNOWN
- collections as C: UNKNOWN
- csv: UNKNOWN
- datetime: UNKNOWN
- hashlib: UNKNOWN
- io: UNKNOWN
- itertools: UNKNOWN
- json: UNKNOWN
- lxml: 6.1.3
- math: UNKNOWN
- numpy: 2.3.5
- numpy as np: UNKNOWN
- openpyxl: 3.1.5
- openpyxl  # noqa: E402: UNKNOWN
- os: UNKNOWN
- p04_validate_extract: UNKNOWN
- pandas: 3.0.1
- pandas as pd: UNKNOWN
- pathlib: UNKNOWN
- platform: UNKNOWN
- random: UNKNOWN
- rdkit: 2026.9.2
- re: UNKNOWN
- re as _re: UNKNOWN
- shutil: UNKNOWN
- statistics: UNKNOWN
- subprocess: UNKNOWN
- sys: UNKNOWN
- time: UNKNOWN
- urllib: UNKNOWN
- zipfile: UNKNOWN

## Missing Dependencies

Per PROMPT.md, the following were claimed missing but are actually present:

- sklearn: PRESENT (contradicts PROMPT.md claim)

## Sympy Gap

- sympy: NOT INSTALLED — formula verification must use numpy/manual methods. Accuracy may be limited for symbolic checks.
- impact: scripts relying on sympy for formula audit (e.g., build_formula_audit.py) cannot perform symbolic derivation.
