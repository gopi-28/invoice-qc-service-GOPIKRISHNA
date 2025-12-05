import json
import typer
from pathlib import Path

from invoice_qc.extractor.extractor import extract_from_folder
from invoice_qc.validator.validator import validate_invoices

app = typer.Typer(help="Invoice Extraction & Validation CLI")


# -------------------------------------------------------------------
# COMMAND: extract
# -------------------------------------------------------------------
@app.command()
def extract(pdf_dir: str, output: str = "extracted_invoices.json"):
    """
    Extract invoice data from a folder of PDFs.
    """
    typer.echo(f" Extracting from folder: {pdf_dir}")

    invoices = extract_from_folder(pdf_dir)

    with open(output, "w", encoding="utf-8") as f:
        json.dump(invoices, f, indent=2)

    typer.echo(f"✅ Extraction complete. Saved to: {output}")


# -------------------------------------------------------------------
# COMMAND: validate
# -------------------------------------------------------------------
@app.command()
def validate(input: str, report: str = "validation_report.json"):
    """
    Validate invoices from a JSON file.
    """
    typer.echo(f" Validating invoices in: {input}")

    with open(input, "r", encoding="utf-8") as f:
        invoices = json.load(f)

    result = validate_invoices(invoices)

    with open(report, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2)

    typer.echo(f" Validation report saved to: {report}")

    # Print CLI-friendly summary
    summary = result["summary"]
    typer.echo("--------------------------")
    typer.echo(f"Total invoices: {summary['total_invoices']}")
    typer.echo(f"Valid invoices: {summary['valid_invoices']}")
    typer.echo(f"Invalid invoices: {summary['invalid_invoices']}")
    typer.echo("--------------------------")


# -------------------------------------------------------------------
# COMMAND: full-run
# -------------------------------------------------------------------
@app.command()
def full_run(pdf_dir: str, report: str = "validation_report.json"):
    """
    Run extraction + validation in one step.
    """
    typer.echo(" Running full extraction + validation pipeline...")

    invoices = extract_from_folder(pdf_dir)
    result = validate_invoices(invoices)

    with open(report, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2)

    typer.echo(f" Full report saved to: {report}")

    summary = result["summary"]
    typer.echo("--------------------------")
    typer.echo(f"Total invoices: {summary['total_invoices']}")
    typer.echo(f"Valid invoices: {summary['valid_invoices']}")
    typer.echo(f"Invalid invoices: {summary['invalid_invoices']}")
    typer.echo("--------------------------")


# -------------------------------------------------------------------
# Entry point
# -------------------------------------------------------------------
if __name__ == "__main__":
    app()
