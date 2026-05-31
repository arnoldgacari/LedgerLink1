import pandas as pd 
from app.loaders.purchase import load_purchase
from app.loaders.itax import load_itax
from openpyxl import load_workbook
import os
import numpy as np


class LedgerLinkAI:
    def run(
        self,
        purchase_path,
        itax_path,
        purchase_id_col,
        purchase_amt_col,
        itax_id_col,
        itax_amt_col,
        schema_path=None
    ):

        # ✅ Load data
        df_a = load_purchase(purchase_path, purchase_id_col, purchase_amt_col)
        df_b = load_itax(itax_path, itax_id_col, itax_amt_col)

        # ✅ Clean IDs
        df_a["id"] = df_a["id"].astype(str).str.replace(".", "", regex=False).str.strip().str.upper()
        df_b["id"] = df_b["id"].astype(str).str.replace(".", "", regex=False).str.strip().str.upper()

        # ✅ Merge
        merged = df_a.merge(
            df_b,
            on="id",
            how="outer",
            suffixes=("_a", "_b"),
            indicator=True
        )

        # ✅ Status
        merged["status"] = merged["_merge"].map({
            "both": "MATCHED",
            "left_only": "MISSING_IN_ITAX",
            "right_only": "EXTRA_IN_ITAX"
        })

        # ✅ Difference
        merged["difference"] = (
            merged["vat_a"] - merged["vat_b"]
        ).round(2)

        # ✅ Value check
        def check_values(row):
            if pd.notnull(row["vat_a"]) and pd.notnull(row["vat_b"]):
                if abs(row["vat_a"] - row["vat_b"]) <= 1:
                    return "OK"
                else:
                    return "MISMATCH"
            return None

        merged["value_check"] = merged.apply(check_values, axis=1)

        # ✅ Final result
        result = merged[
            ["id", "vat_a", "vat_b", "status", "value_check", "difference"]
        ]
        
        # ✅ Create lookup maps
        vat_a_map = merged.set_index("id")["vat_a"].to_dict()
        vat_b_map = merged.set_index("id")["vat_b"].to_dict()
        status_map = merged.set_index("id")["status"].to_dict()

        # ✅ Create status map (ADD THIS)
        status_map = merged.set_index("id")["status"].to_dict()
         
        # ✅ PURCHASE SIDE
        df_a["recon_status"] = df_a["id"].map(status_map)

        df_a["missing_in_itax"] = df_a["id"].map(
         lambda x: vat_b_map.get(x)
         if status_map.get(x) == "MISSING_IN_ITAX"
         else None
        )

         # ✅ ITAX SIDE
        df_b["recon_status"] = df_b["id"].map(status_map)

        df_b["recon_status"] = df_b["recon_status"].replace({
        "EXTRA_IN_ITAX": "MISSING_IN_PURCHASE"
        })

        df_b["missing_in_purchase"] = df_b["id"].map(
        lambda x: vat_a_map.get(x)
        if status_map.get(x) == "EXTRA_IN_ITAX"
        else None
        )

        # ✅ Metrics
        metrics = {
            "missing_itax": int((merged["status"] == "MISSING_IN_ITAX").sum()),
            "missing_purchase": int((merged["status"] == "EXTRA_IN_ITAX").sum()),
            "missing_id": int((merged["status"] == "MISSING_ID").sum()),
        }
     # ✅ EXPORT WITH TEMPLATE + DATA
        OUTPUT_DIR = "data/outputs"
        os.makedirs(OUTPUT_DIR, exist_ok=True)

        output_path = os.path.join(OUTPUT_DIR, "reconciliation_output.xlsx")

        with pd.ExcelWriter(output_path, engine="openpyxl") as writer:

    # ✅ ALWAYS WRITE BASE SHEETS FIRST (VERY IMPORTANT 🔥)
            df_a.to_excel(writer, sheet_name="Purchase Register", index=False)
            df_b.to_excel(writer, sheet_name="iTax Data", index=False)
        result.to_excel(writer, sheet_name="Full Reconciliation", index=False)

    # ✅ TEMPLATE SHEET (OPTIONAL)
        if schema_path:
         wb = load_workbook(schema_path)
        ws = wb.active

        # ✅ inject values
        ws["B2"] = metrics["missing_itax"]
        ws["B3"] = metrics["missing_purchase"]
        ws["B4"] = metrics["missing_id"]

        temp_file = os.path.join(OUTPUT_DIR, "temp_template.xlsx")
        wb.save(temp_file)

        try:
            df_template = pd.read_excel(temp_file, header=None)
            df_template.to_excel(
                writer,
                sheet_name="Summary",
                index=False,
                header=False
            )
        except Exception as e:
            print("⚠ Template error:", e)

        # ✅ FINAL RETURN
        return result, output_path
 












