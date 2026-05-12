"""
AI Summarization Module
Uses the 2026 Unified Google Gen AI SDK for Gemini 2.5 Flash.
"""

import os
import time
from google import genai
from dotenv import load_dotenv

load_dotenv()

# Modern 2026 Client initialization
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

def summarize_text(text, file_name="document"):
    """
    Summarize text using the gemini-2.5-flash model via the new unified SDK.
    """
    if not text:
        return "No content found to summarize."

    # Truncate for efficiency
    max_chars = 50000
    if len(text) > max_chars:
        text = text[:max_chars] + "\n\n[... truncated ...]"

    prompt = (
        f"Provide a concise, professional summary of the document: '{file_name}'.\n"
        f"The summary must be 5 to 10 sentences long and capture the core themes, "
        f"key findings, and main conclusions. Do not simply restate the text; "
        f"distill the information into an executive-style briefing.\n\n"
        f"Document Content:\n{text}"
    )

    max_retries = 3
    for attempt in range(max_retries):
        try:
            # Using gemini-2.5-flash
            response = client.models.generate_content(
                model='gemini-2.5-flash',
                contents=prompt
            )
            
            if not response or not response.text:
                return "Summary could not be generated (possible safety block)."
            
            return response.text.strip()

        except Exception as e:
            err_msg = str(e)
            # Handle Quota (429) AND Service Unavailable/High Demand (503)
            if any(code in err_msg for code in ["429", "503"]) or "quota" in err_msg.lower():
                if attempt < max_retries - 1:
                    wait_time = 10 * (attempt + 1)
                    print(f"  [RETRY] Google is busy or quota reached. Waiting {wait_time}s...")
                    time.sleep(wait_time)
                    continue
                else:
                    return "Gemini 2.5 Flash Quota reached. Please try again in 1 hour."
            
            return f"Summarization failed: {err_msg}"

    return "Summarization failed: Unknown error."