import sys
sys.stdout.reconfigure(encoding='utf-8')

import csv
import os

# Search for all CSV files in PLAN_E
for root, dirs, files in os.walk('F:/偷偷做点东西/Critical-Metals-Research-v0.2/PLAN_E'):
    for f in files:
        if f.endswith('.csv'):
            path = os.path.join(root, f)
            print(path)
