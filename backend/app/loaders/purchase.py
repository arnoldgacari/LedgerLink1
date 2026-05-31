import pandas as pd
def load_purchase(file_path, id_col, amt_col):
    df = pd.read_excel(file_path)

    # ✅ Safety check
    if id_col not in df.columns or amt_col not in df.columns:
        raise ValueError(f"Columns not found. Available columns: {list(df.columns)}")

    # ✅ Rename dynamically
    df = df.rename(columns={
        id_col: "id",
        amt_col: "vat"
    })

    # ✅ Clean IDs
    df["id"] = df["id"].fillna("MISSING_ID")

    df["id"] = (
      df["id"]
      .astype(str)
      .str.replace(r"[^\w/]", "", regex=True)
      .str.upper()
)

    # ✅ Clean VAT
    df["vat"] = pd.to_numeric(df["vat"], errors="coerce")

    # ✅ Drop invalid rows
  

    return df







