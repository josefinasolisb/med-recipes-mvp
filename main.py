from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, ContextTypes, filters

import os
from dotenv import load_dotenv
from pathlib import Path
import json

from scripts.google_client import GoogleClient
from scripts.log_receta import log_receta
from scripts.ocr_utils import extract_text  # OCR module
from scripts.gpt_client import analyze  # GPT module

# Load environment variables
load_dotenv()
BOT_TOKEN = os.getenv("BOT_TOKEN", "PUT_YOUR_TOKEN_HERE")

# Create /database directory if it doesn't exist
Path("database").mkdir(exist_ok=True)

# Initialize Google Client
gclient = GoogleClient()

# Handler for photos
async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    photo = update.message.photo[-1]  # Get highest resolution version
    file = await context.bot.get_file(photo.file_id)

    # Define filename and local path
    filename = f"{user.username or user.id}_{photo.file_id}.jpg"
    filepath = f"database/{filename}"

    # Download the image locally
    await file.download_to_drive(filepath)
    print(f"Saved photo locally: {filepath}")

    # Upload to Google Drive
    image_url = gclient.upload_image(filepath, filename)
    print(f"Uploaded to Drive: {image_url}")

    # Get user info
    username = user.username or str(user.id)
    contact_info = "unknown"  # Placeholder, can be phone/email in future

    # Extract OCR text and suggestions from image
    ocr_result = extract_text(filepath)
    ocr_text = ocr_result["texto_detectado"]

    print(f"OCR Extracted: {ocr_text[:80]}...")

    # Analyze with GPT
    try:
        gpt_result = analyze(ocr_text)
        meds = gpt_result.get("medicamentos", [])

        if meds:
            confidences = [m.get("confianza", 0) for m in meds]
            score = confidences[0] if len(confidences) == 1 else round(sum(confidences) / len(confidences), 2)
        else:
            score = None

        json_str = json.dumps(gpt_result, ensure_ascii=False)

    except Exception as e:
        print("Error in GPT analysis:", e)
        score = None
        json_str = "{}"

    # Log everything in Google Sheets
    log_receta(
        username=username,
        contact_info=contact_info,
        image_url=image_url,
        score=score,
        json=json_str,
        ocr_text=ocr_text
    )

    # Notify user
    reply = "Receta recibida y registrada. Gracias por enviarla."
    await update.message.reply_text(reply)

# Handler for other messages
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    print(f"Message from {user.username or user.id}")
    await update.message.reply_text("Mensaje recibido!")

if __name__ == "__main__":
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    # Register handlers
    app.add_handler(MessageHandler(filters.PHOTO, handle_photo))
    app.add_handler(MessageHandler(filters.TEXT, handle_message))

    print("Bot is running...")
    app.run_polling()
