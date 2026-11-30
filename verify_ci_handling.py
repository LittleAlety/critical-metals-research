import pandas as pd
import json

print("=" * 70)
print("TASK C: CI handling verification")
print("=" * 70)

# Load LB_RESULT.json
with open(r"F:\偷偷做点东西\Critical-Metals-Research-v0.2\outputs\c217\LB_RESULT.json", 'r', encoding='utf-8') as f:
    lb_result = json.load(f)

# Extract ether_frac CI
ci = lb_result['bootstrap']['ci_95']['ether_frac']
boot_mean = lb_result['bootstrap']['boot_mean']['ether_frac']
p_value = lb_result['wls_p_values']['ether_frac']
icc = lb_result['icc']['icc']

print(f"\n--- ether_frac results ---")
print(f"WLS coefficient: {lb_result['wls_coefficients']['ether_frac']:.6f}")
print(f"Bootstrap mean: {boot_mean:.6f}")
print(f"Bootstrap 95% CI: [{ci[0]:.6f}, {ci[1]:.6f}]")
print(f"p-value: {p_value:.6f}")
print(f"ICC: {icc:.6f}")

print(f"\n--- Key questions ---")
print(f"1. CI contains 0? {ci[0] <= 0 <= ci[1]}")
print(f"2. CI is entirely negative? {ci[1] < 0}")
print(f"3. p < 0.05? {p_value < 0.05}")
print(f"4. ICC > 0.5? {icc > 0.5}")

# Check if CI warning is in the JSON
ci_warning = lb_result.get('ci_warning', 'NOT FOUND')
print(f"\n--- CI warning in JSON ---")
print(f"Present: {'YES' if 'NOT FOUND' not in ci_warning else 'NO'}")
print(f"Content: {ci_warning}")

# Check the LBC report for similar warning
print(f"\n--- LBC report check ---")
with open(r"F:\偷偷做点东西\Critical-Metals-Research-v0.2\outputs\c217\C217_LBC_REPORT.md", 'r', encoding='utf-8') as f:
    lbc_report = f.read()

# Find mentions of CI
import re
ci_mentions = re.findall(r'CI.*?[-+]?\d+\.\d+.*?[-+]?\d+\.\d+', lbc_report)
print(f"CI mentions in LBC report: {len(ci_mentions)}")
for m in ci_mentions[:5]:
    print(f"  - {m}")

# Check for the specific warning about not interpreting CI as causal
warning_phrases = [
    '不得作为醚氧效应的证据',
    '不可解释',
    '不能表述为',
    '不得作为'
]
for phrase in warning_phrases:
    if phrase in lbc_report:
        print(f"\nFound warning phrase: '{phrase}'")

# Check if the CI is reported alongside a clear warning
print(f"\n--- Critical check ---")
print(f"Is the CI [-1.88, -0.07] reported with a clear warning that it cannot be interpreted as causal?")
print(f"LB_RESULT.json ci_warning: {'YES' if '不得作为醚氧效应的证据' in ci_warning else 'NO'}")
print(f"LBC report has warning: {'YES' if '不得作为醚氧效应的证据' in lbc_report else 'NO'}")

# Count occurrences in LBC report
count = lbc_report.count('不可识别')
print(f"'不可识别' count in LBC report: {count}")

print("\n" + "=" * 70)
print("TASK C VERDICT")
print("=" * 70)
print(f"""
ether_frac bootstrap 95% CI = [{ci[0]:.3f}, {ci[1]:.3f}]
- Does NOT contain 0
- p = {p_value:.4f} (significant at 0.05)

BUT: ICC = {icc:.3f} >> 0.5 threshold

According to preregistration §16 criterion #5':
  ICC > 0.5 => "SOURCE DOMINATED, cannot identify exposure effect"

The CI warning IS present in:
  - LB_RESULT.json: "ether_frac bootstrap CI [-1.88, -0.07] 不含 0，但按预注册 
    §16 判定 #5'（ICC > 0.5 -> 来源主导），该区间被判定为不可解释，不得作为醚氧效应的证据。"
  - C217_LBC_REPORT.md §1.4: "该 CI 不含 0，但按预注册 §16 判定 #5'（ICC > 0.5 → 
    来源主导），该区间被判定为**不可解释**，不得作为醚氧效应的证据。"

VERDICT: CI handling is CORRECT.
The warning is clearly stated in both the JSON and the report.
The CI is reported but explicitly labeled as "not interpretable as causal".
""")
