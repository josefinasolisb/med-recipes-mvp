# Med Recipes MVP

This is a Telegram bot that processes photos of handwritten medical prescriptions using OCR and GPT. It extracts and logs structured information about detected medications into Google Sheets and uploads the original images to Google Drive.

## Features

- Upload a prescription via Telegram
- Extract medication names using OCR + GPT
- Validate medicine names with fuzzy matching
- Save image + analysis in Google Drive & Sheets
- Keeps credentials and secrets secure (via `.env`)

## Quickstart (for demo or local use)

- Clone the repo:

git clone https://github.com/your-username/med-recipes-mvp.git
cd med-recipes-mvp

## 📁 File Structure

├── main.py                    # Entry point for Telegram bot

├── .env                       # Secrets (not committed)

├── scripts/                   # Core logic: OCR, GPT, logging, Drive

│     ├── google_client.py       # Google Drive/Sheets logic

│     ├── gpt_client.py          # Sends OCR output to GPT

│     ├── log_receta.py          # Logs image and analysis

│     ├── ocr_utils.py           # OCR and fuzzy matching

├── database/
│     └── meds.json              # Store local meds info

├── credentials.json           # Google API auth (not committed)

├── vision-credentials.json    # Google Vision API auth (not committed)

├── credentials.example.json   # Template for Google API credentials

├── vision-credentials.example.json # Template for Vision API credentials

├── env.example                # Template for environment variables

├── requirements.txt           # Python dependencies

├── .gitignore                 

└── README.md                  


## Example Flow

1. User sends a photo of a prescription via Telegram.

2. The image is downloaded and stored locally.

3. OCR extracts the raw text.

4. Text is validated and sent to GPT.

5. GPT returns a structured list of medications.

6. Data is saved to Google Sheets and image to Drive.


## Author
Built by @josefinasolisb
