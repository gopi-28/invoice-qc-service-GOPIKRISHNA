1. Overview

This project implements an Invoice Extraction & Quality Control (QC) System.

It performs:

--PDF → JSON Extraction

Using pdfplumber + regex/text heuristics.

--JSON → QC Validation

Applying schema rules, completeness rules, business logic, and anomaly detection.

-- Command-Line Interface

Supports:

* extract

* validate

* full-run (extract + validate)

--**FastAPI HTTP API**

Endpoints:
* /health

* /validate-json

**2.Schema & Validation Design**

**2.1 Invoice Schema**

Each extracted invoice follows this schema:

`{
  "invoice_number": "AUFNR34343",
  "invoice_date": "22.05.2024",
  "due_date": null,
  "seller_name": "ABC Corporation",
  "buyer_name": "Beispielname Unternehmen",
  "currency": "EUR",
  "net_total": 64.0,
  "tax_amount": 12.16,
  "gross_total": 76.16,
  "line_items": [
    {
      "description": "Sterilisationsmittel",
      "quantity": 4,
      "unit_price": 16.0,
      "line_total": 64.0
    }
  ]
}`

**2.2 Validation Rules**

Completeness Rules

* invoice_number must not be empty
* 
* invoice_date must be present and valid
* 
* seller_name and buyer_name must exist (if extractable)
* 
* Totals must exist

Format Rules

* Date must be parseable
* 
* Currency must be one of: ["EUR", "USD", "INR"]

* Totals must be numeric

Business Rules

* net_total + tax_amount ≈ gross_total
* 
* Each line item must satisfy: quantity × unit_price ≈ line_total

Anomaly Rules

* No negative totals
* 
* Duplicate invoices must be flagged
  (duplicate = same invoice_number + seller_name)

**3. Architecture**

Folder structure:

`invoice_qc/

    extractor/
        extractor.py
    validator/
        validator.py
    api/
        main.py
    cli.py
pdfs/

extracted_invoices.json

validation_report.json`

3.1 Extraction Pipeline

PDF → pdfplumber → regex → structured JSON

3.2 Validation Core

JSON → rule engine → per-invoice errors → aggregated summary

3.3 CLI

Runs extractor & validator from terminal.

3.4 FastAPI Service

POST /validate-json

GET /health

**5. CLI Usage**

Extract PDFs
python -m invoice_qc.cli extract pdfs

Validate extracted JSON

python -m invoice_qc.cli validate extracted_invoices.json

Full pipeline (extract + validate)

python -m invoice_qc.cli full-run pdfs

**6. API Usage**

*Start API*

uvicorn invoice_qc.api.main:app --reload --port 8000

*Health check*

Open:

http://127.0.0.1:8000/health

*Interactive API Docs*

Open:

http://127.0.0.1:8000/docs

**7. AI Usage Notes**

Tools used:

* ChatGPT
* Regex generation
* Code scaffolding (FastAPI, Typer)

One example where AI was wrong:

* Using __root__ in Pydantic v2 caused a crash

* Fixed by switching to standard Pydantic v2 BaseModel schema

*8. Assumptions & Limitations*

* PDFs may vary in format. Regex-based extraction may require tuning.

* Only one type of line-item pattern supported (can be extended).

* Due dates may not exist in source PDFs.

* Seller and buyer may be missing in some PDFs.


*9. How This Can Integrate Into a Larger System*

* The /validate-json API can be called by automated document ingestion pipelines.

* PDFs can be uploaded to a storage bucket → this service can run extraction & QC.

* Results can feed into dashboards, ERPs, or accounting systems.

***video***
[https://drive.google.com/file/d/1ls2ep8V0uTCjVkb4V_Ue-lokXu9stPnL/view?usp=drivesdk](**https://drive.google.com/file/d/1ls2ep8V0uTCjVkb4V_Ue-lokXu9stPnL/view?usp=drivesdk**)