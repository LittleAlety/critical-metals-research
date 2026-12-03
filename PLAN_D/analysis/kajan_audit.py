import sys
sys.stdout.reconfigure(encoding='utf-8')

import xml.etree.ElementTree as ET
import csv
import os

xml_path = r'F:\偷偷做点东西\Critical-Metals-Research-v0.2\PLAN_D\raw\literature\kajan2021_fulltext.xml'
csv_path = r'F:\偷偷做点东西\Critical-Metals-Research-v0.2\PLAN_D\raw\literature\kajan2021_ligand_numbers.csv'

with open(xml_path, 'r', encoding='utf-8') as f:
    xml_text = f.read()

# Parse with ElementTree
root = ET.fromstring(xml_text)

# Find table-wrap id=tab3
all_table_wraps = root.findall('.//table-wrap') + root.findall('.//table-wrap-group')
target_tw = None
for tw in all_table_wraps:
    if tw.get('id') == 'tab3':
        target_tw = tw
        break

if target_tw is None:
    print("Table tab3 not found")
    sys.exit(1)

# Extract all rows
all_rows = []
for table in target_tw.findall('.//table'):
    for tr in table.findall('.//tr'):
        row_data = []
        for cell in tr.findall('.//td') + tr.findall('.//th'):
            text = ''.join(cell.itertext()).strip()
            row_data.append(text)
        if row_data and any(row_data):
            all_rows.append(row_data)

# Build records dict from XML
records = {}
for row in all_rows:
    if row[0] in ('Diluent', 'Eu3+\u2009:\u2009TODGA', 'Am3+\u2009:\u2009TODGA'):
        continue
    if len(row) == 6:
        if row[0]:
            records[row[0]] = {'n_Eu': row[1], 'n_Am': row[2]}
        if row[3]:
            records[row[3]] = {'n_Eu': row[4], 'n_Am': row[5]}
    elif len(row) == 3:
        if row[0]:
            records[row[0]] = {'n_Eu': row[1], 'n_Am': row[2]}

print(f"XML extracted {len(records)} diluents from table 3")

# Load CSV - handle BOM properly
csv_data = {}
with open(csv_path, 'r', encoding='utf-8-sig') as f:
    reader = csv.DictReader(f)
    for row in reader:
        csv_data[row['diluent']] = {'n_Eu': row['n_Eu'], 'n_Am': row['n_Am']}

print(f"CSV has {len(csv_data)} diluents")

# Compare
mismatches = []
matched = 0
for diluent, csv_vals in csv_data.items():
    if diluent not in records:
        mismatches.append({
            'diluent': diluent,
            'status': 'MISSING_FROM_XML',
            'csv_eu': csv_vals['n_Eu'],
            'csv_am': csv_vals['n_Am']
        })
        continue
    
    xml_vals = records[diluent]
    eu_match = xml_vals['n_Eu'].strip() == csv_vals['n_Eu'].strip()
    am_match = xml_vals['n_Am'].strip() == csv_vals['n_Am'].strip()
    
    if eu_match and am_match:
        matched += 1
    else:
        mismatches.append({
            'diluent': diluent,
            'status': 'VALUE_MISMATCH',
            'xml_eu': xml_vals['n_Eu'],
            'csv_eu': csv_vals['n_Eu'],
            'xml_am': xml_vals['n_Am'],
            'csv_am': csv_vals['n_Am']
        })

print(f"\n=== COMPARISON RESULTS ===")
print(f"Matched: {matched}/{len(csv_data)}")
print(f"Mismatches: {len(mismatches)}")

for m in mismatches:
    print(f"\n  Diluent: {m['diluent']} [{m['status']}]")
    if m['status'] == 'MISSING_FROM_XML':
        print(f"    CSV Eu: {m['csv_eu']}, CSV Am: {m['csv_am']}")
    else:
        print(f"    XML Eu: {m['xml_eu']}, CSV Eu: {m['csv_eu']}")
        print(f"    XML Am: {m['xml_am']}, CSV Am: {m['csv_am']}")

# Write audit report
out_dir = r'F:\偷偷做点东西\Critical-Metals-Research-v0.2\PLAN_D\analysis\D01_digitization\B'
os.makedirs(out_dir, exist_ok=True)
out_path = os.path.join(out_dir, 'KAJAN_TABLE_AUDIT.md')

report = f"""# Kajan 2021 Table 3 Audit Report

## Summary
- **XML Table ID**: tab3 (table-wrap-group)
- **CSV Source**: kajan2021_ligand_numbers.csv
- **Total CSV diluents**: {len(csv_data)}
- **XML extracted diluents**: {len(records)}
- **Matches**: {matched}
- **Mismatches**: {len(mismatches)}

## Verification Status
"""

if len(mismatches) == 0:
    report += "**PASS**: All {len(csv_data)} diluents from CSV match values in XML Table 3 exactly.\n\n"
else:
    report += f"**FAIL**: {len(mismatches)} mismatches found.\n\n## Mismatch Details\n\n"
    for m in mismatches:
        report += f"### {m['diluent']}\n"
        report += f"- **Status**: {m['status']}\n"
        if m['status'] == 'MISSING_FROM_XML':
            report += f"- CSV Eu: {m['csv_eu']}, CSV Am: {m['csv_am']}\n"
        else:
            report += f"- XML Eu: `{m['xml_eu']}` vs CSV Eu: `{m['csv_eu']}`\n"
            report += f"- XML Am: `{m['xml_am']}` vs CSV Am: `{m['csv_am']}`\n"
        report += "\n"

report += """## XML Table Content

### Diluents and Coordination Numbers

| Diluent | n_Eu (XML) | n_Am (XML) | n_Eu (CSV) | n_Am (CSV) | Match |
|---------|------------|------------|------------|------------|-------|
"""

for diluent in sorted(csv_data.keys()):
    csv_vals = csv_data[diluent]
    if diluent in records:
        xml_vals = records[diluent]
        eu_match = xml_vals['n_Eu'].strip() == csv_vals['n_Eu'].strip()
        am_match = xml_vals['n_Am'].strip() == csv_vals['n_Am'].strip()
        match_str = "PASS" if (eu_match and am_match) else "FAIL"
    else:
        xml_vals = {'n_Eu': 'N/A', 'n_Am': 'N/A'}
        match_str = "FAIL"
    report += f"| {diluent} | {xml_vals['n_Eu']} | {xml_vals['n_Am']} | {csv_vals['n_Eu']} | {csv_vals['n_Am']} | {match_str} |\n"

report += f"""

## Conclusion

The audit compared CSV extraction against the authoritative XML source (Table 3 from Kajan 2021 paper).

- **Evidence Level**: L2 (Verified against primary source)
- **Result**: {'PASS' if len(mismatches) == 0 else 'FAIL'}

Generated: {__import__('datetime').datetime.now().isoformat()}
"""

with open(out_path, 'w', encoding='utf-8') as f:
    f.write(report)

print(f"\nAudit report written to: {out_path}")
