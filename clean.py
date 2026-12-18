import pandas as pd

# ---- Rules (one place to change them) ----

REQUIRED_COLUMNS = ["service_name", "environment", "platform", "cluster", "namespace"]

# Other spellings of a column name -> the name we use
COLUMN_ALIASES = {
  "service": "service_name",
  "app_name": "service_name"
}

# Other spellings of a platform (already lowerased) -> the official value
PLATFORM_ALIASES = {
  "openshift": "OpenShift",
  "ocp": "OpenShift",
  "pcf": "PCF",
}

VALID_ENVIRONMENTS = {"DEV", "UAT", "PROD"}
VALID_PLATFORMS = {"OpenShift", "PCF"}

def clean(df: pd.DataFrame) -> pd.DataFrame:
  """Return a cleaned copy of one team's sheet. Does not change the input."""
  df = df.copy()

  # 1. Column names: trim, lowercase, spaces -> underscores, then aliases
  df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")
  df = df.rename(columns=COLUMN_ALIASES)

  missing = [col for col in REQUIRED_COLUMNS if col not in df.columns]
  if missing:
    raise ValueError(f"Missing required columns: {missing}. Found: {list(df.columns)}")
  df = df[REQUIRED_COLUMNS]

  # 2. Drop rows wehre every cell is blank
  df = df.dropna(how="all")

  # 3. Text cells: trim spaces, and treat "" as missing
  for col in REQUIRED_COLUMNS:
    df[col] = df[col].astype("str").str.strip()
    df[col] = df[col].mask(df[col] == "")

  # 4. Normalize values
  df["service_name"] = df["service_name"].str.lower()
  df["environment"] = df["environment"].str.upper()
  df["platform"] = (
    df["platform"]
    .str.lower()
    .str.replace(r"[\s_-]+", "", regex=True)
    .replace(PLATFORM_ALIASES)
  )

  return df.reset_index(drop=True)

def find_problems(df: pd.DataFrame) -> pd.DataFrame:
  """Return the rows of a cleaned sheet that break a rule, with the reason."""
  is_openshift = df["platform"] == "OpenShift"

  rules = {
    "missing service_name": df["service_name"].isna(),
    "missing or unknown environment": ~df["environment"].isin(VALID_ENVIRONMENTS),
    "missing or unknown platform": ~df["platform"].isin(VALID_PLATFORMS),
    "OpenShift row missing cluster": is_openshift & df["cluster"].isna(),
    "OpenShift row missing namespace": is_openshift & df["namespace"].isna(),
  }

  found = [df[mask].assign(problem=reason) for reason, mask in rules.items() if mask.any()]
  if not found:
    return pd.DataFrame(columns=[*df.columns, "problem"])
  return pd.concat(found, ignore_index=True)

if __name__ == "__main__":
  raw = pd.read_excel("data/team_cards.xlsx")
  cleaned = clean(raw)

  print("=== COLUMNS: before -> after ===")
  print(list(raw.columns))
  print(list(cleaned.columns))

  print(f"\n=== ROWS: {len(raw)} raw -> {len(cleaned)} cleaned ===")

  print("\n=== CLEANED DATA ===")
  print(cleaned.to_string())

  print("\n=== TYPES ===")
  print(cleaned.dtypes)

  print("\n=== PROBLEMS ===")
  problems = find_problems(cleaned)
  print("None found" if problems.empty else problems.to_string())
