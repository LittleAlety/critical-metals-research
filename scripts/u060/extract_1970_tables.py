import pymupdf
import re
import json
import csv
import os
import sys

PDF = 'F:/偷偷做点东西/scihub/osti_4102449_1970_ternary.pdf'
OUT_DIR = 'F:/偷偷做点东西/Critical-Metals-Research-v0.2/outputs/u060'
os.makedirs(OUT_DIR, exist_ok=True)

d = pymupdf.open(PDF)

# Extract all text from all pages
all_text = []
for i in range(d.page_count):
    t = d[i].get_text()
    all_text.append((i+1, t))

full_text = '\n'.join([t for _, t in all_text])

# Save full text for inspection
with open(os.path.join(OUT_DIR, 'full_text.txt'), 'w', encoding='utf-8') as f:
    f.write(full_text)

print(f"PDF has {d.page_count} pages")
print("Looking for Tables 6-12...")

# Find table sections
for page_num, text in all_text:
    if 'Table 6' in text or 'Table 7' in text or 'Table 8' in text or 'Table 9' in text or 'Table 10' in text or 'Table 11' in text or 'Table 12' in text:
        print(f"\n=== PAGE {page_num} ===")
        print(text[:1500])
        print("...")
