import os
import json
from openai import OpenAI
from dotenv import load_dotenv

# Load OpenAI API key from environment
load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Load model from env or use default
MODEL = os.getenv("GPT_MODEL", "gpt-4o")

def analyze(text: str) -> dict:
    """
    Uses GPT to analyze medical prescription text and return a structured JSON with detected medications.

    Args:
        text (str): Raw OCR-extracted text from a medical image.

    Returns:
        dict: Dictionary containing medication names, confidence scores, and reasoning.
    """
    prompt = (
        "Tu tarea es analizar el texto contenido en una receta médica y devolver una lista estructurada de medicamentos detectados. "
        "Analizarás una imagen que contiene una receta médica, la cual puede estar escrita a mano o impresa, y puede provenir de cualquier especialidad médica. "

        "Tu objetivo es:\n"
        "1. Extraer el texto de la imagen de una receta médica, incluyendo todas las líneas manuscritas o impresas que puedan contener nombres de medicamentos.\n"
        "2. Extraer únicamente el nombre de todos los medicamentos listados en la receta. Siempre habrá al menos un medicamento listado y corresponden a un mismo paciente bajo un solo tratamiento.\n"
        "3. Si no logras identificar claramente un nombre, analiza letra por letra el contenido del texto y otros valores o campos de la receta. "
        "NO INFIERAS nombres de medicamentos basándote en lo que ‘parece’ o ‘suena’ lógico si no concuerda ortográficamente.\n\n"
        "⚠ REGLA CRÍTICA: Si hay una letra poco común claramente visible en el nombre manuscrito como 'x', 'z', 'q', 'y', o 'j', entonces cualquier nombre de medicamento propuesto debe contener obligatoriamente esa letra.\n"
        "—> Si la letra está en el manuscrito pero NO está en el nombre propuesto, debes DESCARTAR ESE NOMBRE. No lo propongas bajo ninguna circunstancia.\n"
        "—> NUNCA reemplaces o ignores letras como la 'x' si están visiblemente escritas. Si no puedes encontrar un nombre real que contenga esa letra y encaje con lo escrito, asigna confianza menor a 60.\n"

        "4. Valida que todos los nombres propuestos sean medicamentos reales, válidos y médicamente coherentes. No inventes ni completes nombres que no se vean claros en la imagen.\n"
        "5. Para cada medicamento detectado, proporciona:\n"
        "   - El nombre del medicamento.\n"
        "   - Un nivel de confianza entre 0 y 100, basado exclusivamente en la legibilidad y coincidencia con el texto manuscrito.\n"
        "     Usa esta escala:\n"
        "     • 95–100: Nombre completamente claro y corresponde a un medicamento real.\n"
        "     • 60–80: Nombre parcialmente legible, con coincidencia razonable.\n"
        "     • Menor a 60: Nombre ambiguo, ilegible o no coincide ortográficamente.\n"
        "   - Justifica cada puntaje en un campo \"razon\", explicando en base a letras visibles, estructura y sentido clínico.\n\n"
        "Devuelve solo un JSON con este formato EXACTO (sin ningún texto extra):\n"
        "{\n"
        "  \"medicamentos\": [\n"
        "    {\n"
        "      \"nombre\": \"NombreDelMedicamento1\",\n"
        "      \"confianza\": valor_entre_0_y_100,\n"
        "      \"razon\": \"Explica brevemente por qué se asignó ese nivel de confianza.\"\n"
        "    }\n"
        "  ]\n"
        "}"
    )

    messages = [
        {"role": "system", "content": "Eres un asistente médico experto en recetas escritas a mano."},
        {"role": "user", "content": f"{prompt}\n\nTexto de la receta:\n'''{text}'''"}
    ]

    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            temperature=0.3
        )
        raw_response = response.choices[0].message.content.strip()
        # Clean raw response
        if raw_response.startswith("```json"):
            raw_response = raw_response.strip("`").removeprefix("json").strip()
        elif raw_response.startswith("```"):
            raw_response = raw_response.strip("`").strip()
            
        try:
            return json.loads(raw_response)
        except json.JSONDecodeError as decode_error:
            print("Error decoding GPT JSON:", decode_error)
            print("Raw GPT response:", raw_response)
            return {"medicamentos": []}

    except Exception as e:
        print("Error calling OpenAI API:", e)
        return {"medicamentos": []}
