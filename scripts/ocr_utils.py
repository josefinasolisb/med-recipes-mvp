import os
import io
import json
from google.cloud import vision
from difflib import get_close_matches

# Set the credentials for Vision API
os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = "vision-credentials.json"

# Load known medicine names from JSON file
with open("database/meds.json", "r", encoding="utf-8") as f:
    meds_data = json.load(f)
    MEDICAMENTOS_CONOCIDOS = [med["nombre"] for med in meds_data]

def extract_text(image_path: str) -> dict:
    """
    Extracts raw text from a medical prescription image and suggests possible matches
    with known medicines using fuzzy matching.

    Args:
        image_path (str): Path to the image file.

    Returns:
        dict: Contains the raw OCR text and a list of medicine suggestions.
    """
    client = vision.ImageAnnotatorClient()

    with io.open(image_path, 'rb') as image_file:
        content = image_file.read()

    image = vision.Image(content=content)
    response = client.document_text_detection(image=image)

    if response.error.message:
        raise Exception(f"Google Vision API error: {response.error.message}")

    raw_text = response.full_text_annotation.text
    cleaned_lines = [line.strip() for line in raw_text.split('\n') if line.strip()]

    suggestions = []
    for line in cleaned_lines:
        for word in line.split():
            match = get_close_matches(word.capitalize(), MEDICAMENTOS_CONOCIDOS, n=1, cutoff=0.75)
            if match:
                suggestions.append({
                    "match_conocido": match[0],
                    "texto_detectado": word,
                    "fuente": line
                })

    return {
        "texto_detectado": "\n".join(cleaned_lines),
        "sugerencias": suggestions
    }
