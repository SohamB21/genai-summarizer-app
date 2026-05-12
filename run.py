"""
Document Summarizer App — Main Flask Application
Connects to Google Drive, parses documents, summarizes via Gemini, and displays results.
"""

import os
import time
from datetime import datetime
from flask import Flask, render_template, redirect, url_for, send_file, flash
from dotenv import load_dotenv

load_dotenv()

from app.services.drive_service import authenticate, download_all_files
from app.services.parser import extract_text
from app.services.ai_engine import summarize_text
from app.services.report_generator import generate_csv, generate_pdf

app = Flask(__name__, template_folder="app/templates")
app.secret_key = os.getenv("FLASK_SECRET_KEY", "dev-secret-key-change-me")

# In-memory store for the latest summaries
latest_summaries = []


@app.route("/")
def index():
    """Home page — shows summaries if available."""
    return render_template("index.html", summaries=latest_summaries)


@app.route("/summarize")
def summarize():
    """
    Main workflow:
    1. Authenticate with Google Drive
    2. Download files to a timestamped folder
    3. Parse and summarize (with rate-limiting delay)
    """
    global latest_summaries
    latest_summaries = []

    folder_id = os.getenv("DRIVE_FOLDER_ID")
    if not folder_id:
        flash("DRIVE_FOLDER_ID not set in .env file!", "error")
        return redirect(url_for("index"))

    gemini_key = os.getenv("GEMINI_API_KEY")
    if not gemini_key:
        flash("GEMINI_API_KEY not set in .env file!", "error")
        return redirect(url_for("index"))

    try:
        # Step 1: Authenticate
        print("\n[1/4] Authenticating with Google Drive...")
        service = authenticate()

        # Step 2: Create timestamped folder and Download
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        run_dir = os.path.join(os.path.dirname(__file__), "data", timestamp)
        
        print(f"[2/4] Downloading documents to {timestamp}...")
        files = download_all_files(service, folder_id, run_dir)

        if not files:
            flash("No supported documents found in the Drive folder.", "warning")
            return redirect(url_for("index"))

        # Step 3 & 4: Parse and summarize
        print("[3/4] Parsing and summarizing documents...")
        for i, f in enumerate(files):
            try:
                # Add a 5-second delay to balance speed and quota limits
                if i > 0:
                    print("  [WAIT] Sleeping 5s to avoid quota limits...")
                    time.sleep(5)

                text = extract_text(f["path"])
                if not text:
                    summary = "Could not extract any text from this document."
                else:
                    summary = summarize_text(text, f["name"])

                latest_summaries.append({
                    "file_name": f["name"],
                    "summary": summary,
                    "drive_link": f.get("webViewLink", "#"),
                })
                print(f"  [OK] Summarized: {f['name']}")
            except Exception as e:
                latest_summaries.append({
                    "file_name": f["name"],
                    "summary": f"Error processing file: {str(e)}",
                    "drive_link": f.get("webViewLink", "#"),
                })
                print(f"  [FAIL] Error summarizing {f['name']}: {e}")

        # Step 5: Generate reports
        print("[4/4] Generating reports...")
        generate_csv(latest_summaries)
        generate_pdf(latest_summaries)

        flash(f"Successfully summarized {len(latest_summaries)} document(s)!", "success")

    except FileNotFoundError as e:
        flash(str(e), "error")
    except Exception as e:
        flash(f"An error occurred: {str(e)}", "error")

    return redirect(url_for("index"))


@app.route("/download/<report_type>")
def download_report(report_type):
    """Download the generated CSV or PDF report."""
    reports_dir = os.path.join(os.path.dirname(__file__), "reports")

    if report_type == "csv":
        filepath = os.path.join(reports_dir, "summaries.csv")
        mimetype = "text/csv"
    elif report_type == "pdf":
        filepath = os.path.join(reports_dir, "summaries.pdf")
        mimetype = "application/pdf"
    else:
        flash("Invalid report type.", "error")
        return redirect(url_for("index"))

    if not os.path.exists(filepath):
        flash("Report not found. Please run summarization first.", "warning")
        return redirect(url_for("index"))

    return send_file(filepath, as_attachment=True, mimetype=mimetype)


if __name__ == "__main__":
    print("\n=== Intelligence Engine ===")
    print("Open http://127.0.0.1:5000 in your browser\n")
    app.run(debug=True, port=5000)
