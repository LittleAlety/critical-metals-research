import pymupdf
import re
import csv
import os

PDF = 'F:/偷偷做点东西/scihub/osti_4102449_1970_ternary.pdf'
OUT_DIR = 'F:/偷偷做点东西/Critical-Metals-Research-v0.2/outputs/u060'
os.makedirs(OUT_DIR, exist_ok=True)

d = pymupdf.open(PDF)

# Extract specific pages for Tables 6-12
table_pages = {
    'Table_6': 63,   # Based on list of tables
    'Table_7': 64,
    'Table_8': 82,  # Found earlier
    'Table_9': 93,  # Found earlier
    'Table_10': 79,  # Interaction effects
    'Table_11': 81,
    'Table_12': 82,
}

for name, page_num in table_pages.items():
    if page_num <= d.page_count:
        text = d[page_num-1].get_text()
        with open(os.path.join(OUT_DIR, f'{name}_page_{page_num}.txt'), 'w', encoding='utf-8') as f:
            f.write(f"=== {name} (Page {page_num}) ===\n\n")
            f.write(text)
        print(f"Extracted {name} from page {page_num}")

# Also extract pages 77-95 which should contain Tables 8-9 and interaction tables
for i in range(76, 95):
    if i < d.page_count:
        text = d[i].get_text()
        with open(os.path.join(OUT_DIR, f'page_{i+1}.txt'), 'w', encoding='utf-8') as f:
            f.write(text)

print("All pages 77-95 extracted")
