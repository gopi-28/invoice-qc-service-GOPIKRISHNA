from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any

from invoice_qc.validator.validator import validate_invoices

app = FastAPI(title="Invoice QC API")

# -----------------------------------------
# HEALTH CHECK
# -----------------------------------------
@app.get("/health")
def health():
    return {"status": "ok"}


# -----------------------------------------
# VALIDATE JSON INVOICES (Pydantic v2)
# -----------------------------------------
class InvoiceModel(BaseModel):
    invoice_number: str | None = None
    invoice_date: str | None = None
    due_date: str | None = None
    seller_name: str | None = None
    buyer_name: str | None = None
    currency: str | None = None
    net_total: float | None = None
    tax_amount: float | None = None
    gross_total: float | None = None
    line_items: list | None = None


@app.post("/validate-json")
def validate_json(invoices: List[Dict[str, Any]]):
    if not isinstance(invoices, list):
        raise HTTPException(status_code=400, detail="Input must be a list of invoices")

    # call your validator core
    result = validate_invoices(invoices)
    return result
