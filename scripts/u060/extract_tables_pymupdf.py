import pymupdf
import csv
import os

PDF = 'F:/偷偷做点东西/scihub/osti_4102449_1970_ternary.pdf'
OUT_DIR = 'F:/偷偷做点东西/Critical-Metals-Research-v0.2/outputs/u060'
os.makedirs(OUT_DIR, exist_ok=True)

d = pymupdf.open(PDF)

# Try PyMuPDF's built-in table extraction on key pages
pages_to_try = {
    'Table_6_page65': 65,
    'Table_7_page66': 66,
    'Table_8_page82': 82,
    'Table_9_page93': 93,
    'Table_10_page79': 79,
    'Table_11_page81': 81,
    'Table_12_page82b': 82,
}

for name, page_num in pages_to_try.items():
    if page_num <= d.page_count:
        page = d[page_num-1]
        tables = page.find_tables()
        print(f"\n=== {name} (page {page_num}) ===")
        print(f"Found {len(tables.tables)} tables")
        for i, table in enumerate(tables.tables):
            print(f"\nTable {i}:")
            df = table.to_pandas()
            print(df.head(20))
            # Save to CSV
            csv_path = os.path.join(OUT_DIR, f'{name}_table_{i}.csv')
            df.to_csv(csv_path, index=False)
            print(f"Saved to {csv_path}")
