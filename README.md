# 📄 Intelligence Engine — Google Drive + Gemini AI

A Flask web application that connects to a Google Drive folder, downloads documents (PDF, DOCX, TXT), and generates AI-powered summaries using **Google Gemini**.

![Python](https://img.shields.io/badge/Python-3.9+-blue?logo=python)
![Flask](https://img.shields.io/badge/Flask-3.1-lightgrey?logo=flask)
![Gemini](https://img.shields.io/badge/Google%20Gemini-2.0%20Flash-orange?logo=google)

---

## ✨ Features

- **Google Drive Integration** — OAuth2 authentication to access a specific Drive folder
- **Multi-format Parsing** — Supports `.pdf`, `.docx`, `.txt`, and Google Docs
- **AI Summarization** — Uses Google Gemini 2.0 Flash for 5–10 sentence summaries
- **Web Interface** — Styled dark-themed dashboard with summary table and Drive links
- **Downloadable Reports** — Export summaries as CSV or styled PDF

---

## 📁 Project Structure

```
genai-summarizer-app/
├── run.py                        # Main Flask application (entry point)
├── requirements.txt              # Python dependencies
├── .env                          # Environment variables (not committed)
├── .gitignore
├── credentials.json              # Google OAuth credentials (not committed)
├── README.md
├── app/
│   ├── __init__.py
│   ├── templates/
│   │   └── index.html            # Web UI template
│   └── services/
│       ├── __init__.py
│       ├── ai_engine.py          # Gemini AI summarization
│       ├── drive_service.py      # Google Drive OAuth & file operations
│       ├── parser.py             # PDF, DOCX, TXT text extraction
│       └── report_generator.py   # CSV & PDF report generation
├── data/                         # Downloaded documents (auto-created)
└── reports/                      # Generated reports (auto-created)
```

---

## 🚀 Setup Instructions

### 1. Clone the Repository

```bash
git clone https://github.com/your-username/genai-summarizer-app.git
cd genai-summarizer-app
```

### 2. Create a Virtual Environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Set Up Google Cloud Credentials

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project (or select an existing one)
3. Enable the **Google Drive API**:
   - Go to **APIs & Services → Library**
   - Search for "Google Drive API" and enable it
4. Create OAuth 2.0 credentials:
   - Go to **APIs & Services → Credentials**
   - Click **Create Credentials → OAuth client ID**
   - Choose **Desktop App**
   - Download the JSON file
5. Rename the downloaded file to `credentials.json` and place it in the project root

### 5. Get a Gemini API Key

1. Go to [Google AI Studio](https://aistudio.google.com/apikey)
2. Click **Create API Key**
3. Copy the key

### 6. Configure Environment Variables

Edit the `.env` file:

```env
GEMINI_API_KEY=your_actual_gemini_api_key
DRIVE_FOLDER_ID=your_google_drive_folder_id
FLASK_SECRET_KEY=any-random-string-here
```

> **How to get the folder ID**: Open the Google Drive folder in your browser. The URL will look like:
> `https://drive.google.com/drive/folders/1AbCdEfGhIjKlMnOpQrStUvWxYz`
> The folder ID is `1AbCdEfGhIjKlMnOpQrStUvWxYz`

### 7. Run the Application

```bash
python run.py
```

Open **http://127.0.0.1:5000** in your browser.

---

## 🖥️ Usage

1. Click **"Start Summarization"** on the web interface
2. On first run, a browser window opens for Google OAuth — sign in and grant access
3. The app downloads all supported documents from your Drive folder
4. Each document is parsed and summarized by Gemini AI
5. Results are displayed in a styled table with links to Drive files
6. Download summaries as **CSV** or **PDF** using the buttons

---

## 📦 Dependencies

| Package                   | Purpose                          |
|---------------------------|----------------------------------|
| Flask                     | Web framework                    |
| google-api-python-client  | Google Drive API                 |
| google-auth-oauthlib      | OAuth2 authentication            |
| google-generativeai       | Google Gemini AI                 |
| PyMuPDF                   | PDF text extraction              |
| python-docx               | DOCX text extraction             |
| fpdf2                     | PDF report generation            |
| python-dotenv             | Environment variable management  |

---

## 📝 Notes

- The app uses **Gemini 2.0 Flash** which is available on the free tier
- Documents longer than 50,000 characters are truncated before summarization
- Google Docs in the Drive folder are automatically exported as plain text
- OAuth tokens are cached in `token.json` so you only need to authenticate once

---

## 📄 License

This project is for educational/assignment purposes.
