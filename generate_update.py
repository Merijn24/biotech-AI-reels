import json
import os
from datetime import datetime
from google import genai
from google.genai import types

DATA_FILE = "updates.json"

# 1. Bestaande updates inladen
if os.path.exists(DATA_FILE):
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        updates = json.load(f)
else:
    updates = []

bestaande_titels = [u.get("title", "") for u in updates]
vandaag = datetime.now().strftime("%Y-%m-%d")

# 2. Gemini client starten (pakt automatisch GEMINI_API_KEY uit GitHub Secrets)
client = genai.Client()

prompt = f"""
Je bent een analist op het snijvlak van biotechnologie, kunstmatige intelligentie en beleggen/financiële markten.
Kies één nieuw, uniek, diepgaand niche-onderwerp voor vandaag ({vandaag}).

Vermijd deze onderwerpen die al behandeld zijn:
{json.dumps(bestaande_titels, ensure_ascii=False)}

Geef je antwoord uitsluitend terug als een geldig JSON-object met exact deze structuur:
{{
  "id": "reel-{vandaag}",
  "date": "{vandaag}",
  "tag": "korte categorie (max 2 woorden)",
  "title": "Pakkende titel van het niche-onderwerp",
  "slides": [
    {{ "type": "hook", "heading": "1. Het kernprobleem", "text": "Beknopte, sterke tekst (2-3 zinnen)" }},
    {{ "type": "mechanism", "heading": "2. Het mechanisme", "text": "Hoe de technologie werkt (2-3 zinnen)" }},
    {{ "type": "example", "heading": "3. Concreet voorbeeld", "text": "Specifiek bedrijf, deal of techniek (2-3 zinnen)" }},
    {{ "type": "impact", "heading": "4. Marktimpact", "text": "Wat dit betekent voor aandelen/waarderingen (2-3 zinnen)" }},
    {{ "type": "risk", "heading": "5. Het risico", "text": "De verborgen beperking of valkuil (2-3 zinnen)" }}
  ]
}}
"""

response = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents=prompt,
    config=types.GenerateContentConfig(
        response_mime_type="application/json"
    ),
)

nieuwe_update = json.loads(response.text)

# 3. Nieuwe update bovenaan zetten en opslaan
updates.insert(0, nieuwe_update)

with open(DATA_FILE, "w", encoding="utf-8") as f:
    json.dump(updates, f, ensure_ascii=False, indent=2)

print(f"Gelukt! Toegevoegd: {nieuwe_update['title']}")
