"""
Document Parser Module
Handles text extraction from PDF, DOCX, and TXT files.
"""

import os
import fitz  # PyMuPDF
import docx

def extract_text(file_path):
    """
    Extract text from a local file based on its extension.
    Supported: .pdf, .docx, .txt
    """
    if not os.path.exists(file_path):
        return ""

    ext = os.path.splitext(file_path)[1].lower()
    text = ""

    try:
        if ext == ".pdf":
            with fitz.open(file_path) as doc:
                for page in doc:
                    text += page.get_text()
        
        elif ext == ".docx":
            doc = docx.Document(file_path)
            text = "\n".join([para.text for para in doc.paragraphs])
            
        elif ext == ".txt":
            # Try utf-8 first, fallback to latin-1
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    text = f.read()
            except UnicodeDecodeError:
                with open(file_path, "r", encoding="latin-1") as f:
                    text = f.read()
                    
    except Exception as e:
        print(f"  [ERROR] Parsing {file_path}: {e}")
        return ""

    return text.strip()