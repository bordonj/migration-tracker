import pandas as pd

# 1. Load the spreadsheet in a DataFrame
df = pd.read_excel("data/team_cards.xlsx")

# 2. Size
print("\n=== SHAPE ( rows, columns) ===")
print(df.shape)

# 3. Column Names
print("\n=== COLUMNS ===")
print(list(df.columns))

# 4. Types (plus non-null counts)
print("\n=== INFO ===")
df.info()

# 5. Missing values per column
print("\n=== MISSING VALUES PER COLUMN ===")
print(df.isna().sum())

# 6. First rows
print("\n=== FIRST 10 ROWS ===")
print(df.head(10))

# 7. Exact duplicate rows
print("\n === DUPLICATE ROWS ===")
print(df.duplicated().sum())

# 8. Distinct values in each text column
print("\n=== DISTINCT VALUES PER TEXT COLUMN ===")
for col in df.columns:
  print(f"\n{col}:")
  print(df[col].value_counts(dropna=False))

# 9. Which rows have a blank Clustter?
print("\n=== ROWS WITH NO CLUSTER ===")
print(df[df["Cluster"].isna()])