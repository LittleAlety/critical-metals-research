import pandas as pd

xlsx_path = r"F:\偷偷做点东西\Critical-Metals-Research-v0.2\datasets\raw\D16\au2c00122_si_002.xlsx"
df_train = pd.read_excel(xlsx_path, sheet_name='training set')
print("Columns:", list(df_train.columns))
