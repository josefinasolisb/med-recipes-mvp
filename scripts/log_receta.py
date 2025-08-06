import os
from scripts.google_client import GoogleClient

def log_receta(
    username: str,
    contact_info: str,
    image_url: str,
    score: float | str = "XX",  
    json: str = "{}",
    ocr_text: str = ""
):
    """
    Logs the medical image metadata, OCR text, and GPT JSON result to Google Sheets.

    Args:
        username (str): Telegram username or user ID.
        contact_info (str): Contact info like phone or email (placeholder).
        image_url (str): Public URL of the image uploaded to Google Drive.
        score (float | str): Score from GPT (avg confidence) or "XX" on failure.
        json (str): GPT-generated analysis (JSON format as string).
        ocr_text (str): Raw OCR text extracted from the image.
    """
    client = GoogleClient()

    # Append a row to the connected Google Sheet
    client.append_row(
        username=username,
        contact_info=contact_info,
        image_url=image_url,
        score=score,            
        json=json,
        ocr_text=ocr_text
    )

    print(f"Image logged for user '{username}' with OCR and GPT data.")
