import os
from datetime import datetime
import pickle
import gspread

from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request


class GoogleClient:
    def __init__(self, credentials_path: str = "credentials.json", token_path: str = "token.pickle"):
        self.folder_id = os.getenv("DRIVE_FOLDER_ID")
        self.sheet_id = os.getenv("SHEET_ID")

        scopes = [
            "https://www.googleapis.com/auth/drive.file",
            "https://www.googleapis.com/auth/spreadsheets"
        ]

        creds = None
        if os.path.exists(token_path):
            with open(token_path, "rb") as token:
                creds = pickle.load(token)

        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                flow = InstalledAppFlow.from_client_secrets_file(credentials_path, scopes)
                creds = flow.run_local_server(port=0)

            with open(token_path, "wb") as token:
                pickle.dump(creds, token)

        self.creds = creds
        self.drive_service = build("drive", "v3", credentials=self.creds)
        self.sheet_client = gspread.authorize(self.creds)
        self.worksheet = self.sheet_client.open_by_key(self.sheet_id).sheet1

    def upload_image(self, filepath: str, filename: str) -> str:
        file_metadata = {
            "name": filename,
            "parents": [self.folder_id]
        }
        media = MediaFileUpload(filepath, mimetype="image/jpeg")

        file = self.drive_service.files().create(
            body=file_metadata,
            media_body=media,
            fields="id"
        ).execute()

        file_id = file.get("id")

        self.drive_service.permissions().create(
            fileId=file_id,
            body={"role": "reader", "type": "anyone"},
        ).execute()

        return f"https://drive.google.com/uc?id={file_id}"

    def append_row(self, username: str, contact_info: str, image_url: str,
                   score: str = "XX", json: str = "{}", ocr_text: str = ""):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        image_formula = f'=IMAGE("{image_url}")'

        # Structured row data to align with sheet headers
        row_data = {
        "Timestamp": timestamp,
        "Usuario": username,
        "Info contacto": contact_info,
        "Imagen": image_formula,
        "Json": json,
        "Scoring": float(score) if isinstance(score, (int, float)) or str(score).replace('.', '', 1).isdigit() else score,
        "OCR": ocr_text
}

        try:
            headers = self.worksheet.row_values(1)
            aligned_row = [row_data.get(h, "") for h in headers]
            self.worksheet.append_row(aligned_row, value_input_option="USER_ENTERED")
            print(f" Row successfully added for user '{username}'")

        except Exception as e:
            print(" Error appending row to Google Sheet:", e)
