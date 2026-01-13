import pandas as pd
from sqlalchemy import create_engine
from config import DB_CONFIG

# =========================
# CONFIG
# =========================

EXCEL_FILE = "1.xlsx"   # Your Excel file

# Create MySQL connection using config
connection_string = f"mysql+pymysql://{DB_CONFIG['user']}:{DB_CONFIG['password']}@{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['database']}"
engine = create_engine(connection_string)

# =========================
# READ EXCEL
# =========================

# Load both sheets
xls = pd.ExcelFile(EXCEL_FILE)

sheet1_name = xls.sheet_names[0]   # First sheet
sheet2_name = xls.sheet_names[1]   # Second sheet

df1 = pd.read_excel(xls, sheet_name=sheet1_name)
df2 = pd.read_excel(xls, sheet_name=sheet2_name)

# =========================
# CREATE TABLES IN DB
# =========================

# Use sheet names as table names
table1_name = sheet1_name  # "Advance"
table2_name = sheet2_name   # "Deposit"

df1.to_sql(table1_name, engine, if_exists="replace", index=False)
df2.to_sql(table2_name, engine, if_exists="replace", index=False)

print("Database & tables created successfully!")
print(f"Table 1 → {table1_name}")
print(f"Table 2 → {table2_name}")
print(f"\nRows imported:")
print(f"  {table1_name}: {len(df1)} rows")
print(f"  {table2_name}: {len(df2)} rows")
 