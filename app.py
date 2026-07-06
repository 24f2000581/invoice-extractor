from fastapi import FastAPI
from pydantic import BaseModel
import re
from datetime import datetime

app = FastAPI()


class InvoiceRequest(BaseModel):
    text: str


class InvoiceResponse(BaseModel):
    vendor: str
    amount: float
    currency: str
    date: str


def extract_fields(text: str):

    # ---- Vendor ----
    vendor = ""
    m = re.search(r"Vendor[:\-]?\s*(.+)", text, re.I)
    if m:
        vendor = m.group(1).strip()

    # ---- Amount ----
    amount = 0.0
    m = re.search(r"(\d+(?:\.\d{1,2})?)", text)
    if m:
        amount = float(m.group(1))

    # ---- Currency ----
    currency = ""
    m = re.search(r"\b(USD|EUR|GBP)\b", text, re.I)
    if m:
        currency = m.group(1).upper()

    # ---- Date ----
    date = ""
    m = re.search(r"\d{4}-\d{2}-\d{2}", text)
    if m:
        date = m.group(0)

    return vendor, amount, currency, date


@app.post("/extract", response_model=InvoiceResponse)
def extract(req: InvoiceRequest):

    text = (req.text or "").strip()

    # Safe fallback for empty input (NO 500 error)
    if not text:
        return InvoiceResponse(
            vendor="",
            amount=0.0,
            currency="",
            date=""
        )

    vendor, amount, currency, date = extract_fields(text)

    return InvoiceResponse(
        vendor=vendor,
        amount=amount,
        currency=currency,
        date=date
    )