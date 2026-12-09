import sys
sys.stdout.reconfigure(encoding='utf-8')

import xml.etree.ElementTree as ET
import re
import csv
import os

xml_path = r'F:\偷偷做点东西\Critical-Metals-Research-v0.2\PLAN_D\raw\literature\kajan2021_fulltext.xml'
csv_path = r'F:\偷偷做点东西\Critical-Metals-Research-v0.2\PLAN_D\raw\literature\kajan2021_ligand_numbers.csv'

# Parse XML
with open(xml_path, 'r', encoding='utf-8') as f:
    xml_text = f.read()

# Extract all table-wrap elements
table_wraps = re.findall(r'<table-wrap\b[^>]*>.*?</table-wrap>', xml_text, re.DOTALL)
print(f"Found {len(table_wraps)} table-wrap elements")

# Look at table-wrap 3 (index 2) - should be the coordination numbers table
tw3 = table_wraps[2]
print("\n=== TABLE 3 RAW ===")
print(tw3[:2000])

# Extract the table HTML from it
table_match = re.search(r'<table[^>]*>(.*?)</table>', tw3, re.DOTALL)
if table_match:
    table_html = table_match.group(0)
    print("\n=== TABLE HTML ===")
    print(table_html[:2000])
    
    # Extract all rows
    rows = re.findall(r'<tr>(.*?)</tr>', table_html, re.DOTALL)
    print(f"\nFound {len(rows)} rows")
    
    for i, row in enumerate(rows):
        # Extract cells
        cells = re.findall(r'<td[^>]*>(.*?)</td>', row, re.DOTALL)
        # Strip tags from cell content
        clean_cells = []
        for cell in cells:
            # Remove all tags
            clean = re.sub(r'<[^>]+>', '', cell)
            clean_cells.append(clean.strip())
        print(f"Row {i}: {clean_cells}")

# Also try parsing with ElementTree for better structure
print("\n\n=== ElementTree parsing ===")
root = ET.fromstring(xml_text)

table_wraps_xml = root.findall('.//table-wrap')

for tw in table_wraps_xml:
    tid = tw.get('id', 'NO_ID')
    label_el = tw.find('label')
    label_text = label_el.text if label_el is not None else 'NO LABEL'
    caption_el = tw.find('caption')
    caption_text = ''
    if caption_el is not None:
        caption_text = ''.join(caption_el.itertext())
    
    # Look for table with coordination numbers (n_Eu, n_Am)
    if 'slope' in caption_text.lower() or 'Eu' in caption_text:
        print(f"\nTable id={tid}, caption={caption_text[:100]}")
        # Find table element
        table = tw.find('.//table')
        if table is not None:
            # Get all rows
            for tr in table.findall('.//tr'):
                row_text = []
                for td in tr.findall('.//td'):
                    text = ''.join(td.itertext())
                    row_text.append(text.strip())
                if row_text:
                    print(f"  Row: {row_text}")
