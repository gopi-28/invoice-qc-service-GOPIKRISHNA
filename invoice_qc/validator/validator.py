from typing import List, Dict
from datetime import datetime


# ---------------------------------------------------------
# Helper function to safely parse dates
# ---------------------------------------------------------
def parse_date(date_str):
    if not date_str:
        return None
    for fmt in ("%d.%m.%Y", "%Y-%m-%d", "%d/%m/%Y"):
        try:
            return datetime.strptime(date_str, fmt)
        except:
            pass
    return None


# ---------------------------------------------------------
# Main validation logic
# ---------------------------------------------------------
def validate_invoice(invoice: Dict, seen_invoices: set) -> Dict:
    errors = []

    # -------------------------- COMPLETENESS RULES --------------------------
    required_fields = [
        "invoice_number",
        "invoice_date",
        "seller_name",
        "buyer_name",
        "net_total",
        "tax_amount",
        "gross_total"
    ]

    for field in required_fields:
        if invoice.get(field) in (None, "", []):
            errors.append(f"missing_field: {field}")

    # -------------------------- FORMAT / TYPE RULES -------------------------
    # Validate date format
    date_obj = parse_date(invoice.get("invoice_date"))
    if date_obj is None:
        errors.append("invalid_format: invoice_date")

    # Validate currency
    allowed_currencies = ["EUR", "USD", "INR"]
    currency = invoice.get("currency")
    if currency and currency not in allowed_currencies:
        errors.append("invalid_currency: currency")

    # Validate totals are numbers
    for f in ["net_total", "tax_amount", "gross_total"]:
        try:
            float(invoice.get(f))
        except:
            errors.append(f"invalid_number: {f}")

    # -------------------------- BUSINESS RULES ------------------------------
    # Rule: net_total + tax_amount ≈ gross_total
    try:
        if abs((invoice["net_total"] + invoice["tax_amount"]) - invoice["gross_total"]) > 0.1:
            errors.append("business_rule_failed: totals_mismatch")
    except:
        pass

    # Rule: each line item total ≈ quantity * unit_price
    for item in invoice.get("line_items", []):
        try:
            if abs(item["quantity"] * item["unit_price"] - item["line_total"]) > 0.1:
                errors.append("business_rule_failed: line_item_mismatch")
        except:
            errors.append("invalid_line_item_structure")

    # -------------------------- ANOMALY RULES -------------------------------
    # Rule: no negative amounts
    if invoice.get("net_total", 0) < 0 or invoice.get("gross_total", 0) < 0:
        errors.append("anomaly: negative_totals")

    # Duplicate check: invoice_number + seller_name
    identifier = (invoice.get("invoice_number"), invoice.get("seller_name"))
    if identifier in seen_invoices:
        errors.append("duplicate_invoice")
    else:
        seen_invoices.add(identifier)

    # ---------------------------------------------------------
    return {
        "invoice_id": invoice.get("invoice_number", "UNKNOWN"),
        "is_valid": len(errors) == 0,
        "errors": errors
    }


# ---------------------------------------------------------
# VALIDATE A LIST OF INVOICES
# ---------------------------------------------------------
def validate_invoices(invoices: List[Dict]) -> Dict:
    results = []
    seen = set()
    error_counts = {}

    for invoice in invoices:
        result = validate_invoice(invoice, seen)
        results.append(result)

        # Count errors for summary
        for err in result["errors"]:
            error_counts[err] = error_counts.get(err, 0) + 1

    summary = {
        "total_invoices": len(invoices),
        "valid_invoices": sum(1 for r in results if r["is_valid"]),
        "invalid_invoices": sum(1 for r in results if not r["is_valid"]),
        "error_counts": error_counts
    }

    return {
        "results": results,
        "summary": summary
    }
