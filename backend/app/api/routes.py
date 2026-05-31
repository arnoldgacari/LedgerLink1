from fastapi import APIRouter, UploadFile, File, Form
from fastapi.responses import FileResponse
import shutil
import os
import numpy as np
import pandas as pd

from app.core.engine import LedgerLinkAI

router = APIRouter()

UPLOAD_DIR = "data/uploads"
OUTPUT_DIR = "data/outputs"

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)


# ✅ GET COLUMNS
@router.post("/get-columns/")
async def get_columns(file: UploadFile = File(...)):
    temp_path = os.path.join(UPLOAD_DIR, file.filename)

    with open(temp_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    df = pd.read_excel(temp_path)

    return {"columns": list(df.columns)}


# ✅ RECONCILE
@router.post("/reconcile/")
async def reconcile(
    purchase_file: UploadFile = File(...),
    itax_file: UploadFile = File(...),
    purchase_id_col: str = Form(...),
    purchase_amt_col: str = Form(...),
    itax_id_col: str = Form(...),
    itax_amt_col: str = Form(...),
    schema_file: UploadFile = File(None)
):

    purchase_path = os.path.join(UPLOAD_DIR, "purchase.xlsx")
    itax_path = os.path.join(UPLOAD_DIR, "itax.xlsx")

    with open(purchase_path, "wb") as f:
        shutil.copyfileobj(purchase_file.file, f)

    with open(itax_path, "wb") as f:
        shutil.copyfileobj(itax_file.file, f)

    # ✅ FIXED: SCHEMA HANDLING
    schema_path = None

    if schema_file:
        schema_path = os.path.join(UPLOAD_DIR, "schema.xlsx")
        with open(schema_path, "wb") as f:
            shutil.copyfileobj(schema_file.file, f)

    engine = LedgerLinkAI()

    # ✅ FIXED: PASS schema_path
    result, file_path = engine.run(
        purchase_path,
        itax_path,
        purchase_id_col,
        purchase_amt_col,
        itax_id_col,
        itax_amt_col,
        schema_path
    )

    result = result.replace({np.nan: None})

    # ✅ FIXED: MATCH DOWNLOAD ROUTE
    return {
        "data": result.to_dict(orient="records"),
        "download_url": "/download/report"
    }


# ✅ FIXED: DOWNLOAD ROUTE (OUTSIDE FUNCTION)
@router.get("/download/report")
def download_report():
    file_path = os.path.join(OUTPUT_DIR, "reconciliation_output.xlsx")

    return FileResponse(
        file_path,
        filename="LedgerLinkAI_Report.xlsx",
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
