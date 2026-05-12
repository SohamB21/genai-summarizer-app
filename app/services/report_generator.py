"""
Report Generator Module
Creates downloadable CSV and PDF reports from summaries.
"""

import os
import csv
from fpdf import FPDF

REPORTS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "reports")


def generate_csv(summaries, filename="summaries.csv"):
    """
    Generate a CSV report from summaries.
    Each row: File Name, Summary
    Returns the file path.
    """
    os.makedirs(REPORTS_DIR, exist_ok=True)
    filepath = os.path.join(REPORTS_DIR, filename)

    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["File Name", "Summary"])
        for s in summaries:
            writer.writerow([s["file_name"], s["summary"]])

    return filepath


def generate_pdf(summaries, filename="summaries.pdf"):
    """
    Generate a styled PDF report from summaries.
    Returns the file path.
    """
    os.makedirs(REPORTS_DIR, exist_ok=True)
    filepath = os.path.join(REPORTS_DIR, filename)

    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=20)

    # Title page
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 22)
    pdf.cell(0, 20, "Document Summaries Report", ln=True, align="C")
    pdf.set_font("Helvetica", "", 11)
    pdf.cell(0, 10, f"Total documents summarized: {len(summaries)}", ln=True, align="C")
    pdf.ln(10)

    # Individual summaries
    for i, s in enumerate(summaries, 1):
        if pdf.get_y() > 240:
            pdf.add_page()

        # File name header with blue background
        pdf.set_font("Helvetica", "B", 13)
        pdf.set_fill_color(41, 128, 185)
        pdf.set_text_color(255, 255, 255)
        pdf.cell(0, 10, f"  {i}. {s['file_name']}", ln=True, fill=True)

        # Summary body
        pdf.set_text_color(0, 0, 0)
        pdf.set_font("Helvetica", "", 10)
        pdf.ln(3)
        summary_text = s["summary"].encode("latin-1", "replace").decode("latin-1")
        pdf.multi_cell(0, 6, summary_text)
        pdf.ln(8)

    pdf.output(filepath)
    return filepath
