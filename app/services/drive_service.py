"""
Google Drive Integration Module
Handles OAuth2 authentication, listing files, and downloading documents.
"""

import os
import io
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload

# If modifying these scopes, delete the file token.json.
SCOPES = ["https://www.googleapis.com/auth/drive.readonly"]

SUPPORTED_MIME_TYPES = {
    "application/pdf": ".pdf",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document": ".docx",
    "text/plain": ".txt",
    # Google Docs will be exported as plain text
    "application/vnd.google-apps.document": ".gdoc",
}

# Store downloads inside the data/ folder
DOWNLOAD_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "data")


def authenticate():
    """
    Authenticate with Google using OAuth2.
    Requires a 'credentials.json' file from Google Cloud Console.
    Returns an authorized Google Drive service object.
    """
    creds = None
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
    token_path = os.path.join(base_dir, "token.json")
    creds_path = os.path.join(base_dir, "credentials.json")

    # token.json stores the user's access and refresh tokens
    if os.path.exists(token_path):
        creds = Credentials.from_authorized_user_file(token_path, SCOPES)

    # If there are no (valid) credentials, let the user log in
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not os.path.exists(creds_path):
                raise FileNotFoundError(
                    "credentials.json not found! To set up Google Drive access:\n"
                    "1. Go to https://console.cloud.google.com/apis/credentials\n"
                    "2. Create an OAuth 2.0 Client ID (Desktop App)\n"
                    "3. Download the JSON and save it as 'credentials.json' in the project root."
                )
            flow = InstalledAppFlow.from_client_secrets_file(creds_path, SCOPES)
            creds = flow.run_local_server(port=0)

        # Save the credentials for the next run
        with open(token_path, "w") as token:
            token.write(creds.to_json())

    service = build("drive", "v3", credentials=creds)
    return service


def list_files(service, folder_id):
    """
    List all supported documents inside a Google Drive folder.
    Returns a list of dicts with 'id', 'name', and 'mimeType'.
    """
    query = f"'{folder_id}' in parents and trashed = false"
    print(f"  [DEBUG] Searching folder ID: {folder_id}")
    
    results = (
        service.files()
        .list(
            q=query, 
            fields="files(id, name, mimeType, webViewLink)", 
            pageSize=100,
            supportsAllDrives=True,
            includeItemsFromAllDrives=True
        )
        .execute()
    )
    all_files = results.get("files", [])
    print(f"  [DEBUG] Found {len(all_files)} total files in folder.")
    
    for f in all_files:
        print(f"    - File: {f['name']} (Type: {f['mimeType']})")

    # Filter to supported types only, and resolve shortcuts
    supported = []
    for f in all_files:
        mime_type = f["mimeType"]
        
        # If it's a shortcut, find out what it points to
        if mime_type == "application/vnd.google-apps.shortcut":
            print(f"    [INFO] Resolving shortcut: {f['name']}")
            try:
                # Get the shortcut details to find the targetId
                shortcut_details = service.files().get(
                    fileId=f["id"], 
                    fields="shortcutDetails",
                    supportsAllDrives=True
                ).execute()
                
                target_id = shortcut_details.get("shortcutDetails", {}).get("targetId")
                target_mime = shortcut_details.get("shortcutDetails", {}).get("targetMimeType")
                
                if target_id and target_mime in SUPPORTED_MIME_TYPES:
                    # Replace shortcut info with target info for processing
                    f["id"] = target_id
                    f["mimeType"] = target_mime
                    supported.append(f)
                    print(f"      -> Resolved to: {target_mime}")
            except Exception as e:
                print(f"      [WARN] Could not resolve shortcut {f['name']}: {e}")
        
        elif mime_type in SUPPORTED_MIME_TYPES:
            supported.append(f)

    print(f"  [DEBUG] {len(supported)} files ready for processing (including resolved shortcuts).")
    return supported


def download_file(service, file_info, download_dir):
    """
    Download a single file from Google Drive.
    """
    os.makedirs(download_dir, exist_ok=True)

    file_id = file_info["id"]
    file_name = file_info["name"]
    mime_type = file_info["mimeType"]

    if mime_type == "application/vnd.google-apps.document":
        request = service.files().export_media(fileId=file_id, mimeType="text/plain")
        if not file_name.endswith(".txt"):
            file_name = file_name + ".txt"
    else:
        request = service.files().get_media(fileId=file_id)

    local_path = os.path.join(download_dir, file_name)

    fh = io.BytesIO()
    downloader = MediaIoBaseDownload(fh, request)
    done = False
    while not done:
        _, done = downloader.next_chunk()

    with open(local_path, "wb") as f:
        f.write(fh.getvalue())

    return local_path


def download_all_files(service, folder_id, download_dir):
    """
    List and download all supported files from a Drive folder.
    """
    files = list_files(service, folder_id)
    downloaded = []

    for f in files:
        try:
            path = download_file(service, f, download_dir)
            downloaded.append({
                "name": f["name"],
                "path": path,
                "mimeType": f["mimeType"],
                "webViewLink": f.get("webViewLink", "#"),
            })
            print(f"  [OK] Downloaded: {f['name']}")
        except Exception as e:
            print(f"  [FAIL] Failed to download {f['name']}: {e}")

    return downloaded
