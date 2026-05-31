import pandas as pd


def load_itax(file_path, id_col, amt_col):
    df = pd.read_excel(file_path)

    df = df.rename(columns={
        id_col: "id",
        amt_col: "vat"
    })

    df["id"] = df["id"].fillna("MISSING_ID")

    df["id"] = df["id"].fillna("MISSING_ID")

    df["id"] = (
      df["id"]
      .astype(str)
      .str.replace(r"[^\w/]", "", regex=True)
      .str.upper()
     )

    df["vat"] = pd.to_numeric(df["vat"], errors="coerce")

    return df