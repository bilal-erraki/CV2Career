
import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types


# Chemin vers la racine CV2Career
RACINE_PROJET = Path(__file__).resolve().parents[3]

# Charger les variables du fichier .env
load_dotenv(RACINE_PROJET / ".env")



def interroger_gemini(prompt: str) -> str:
    """Envoyer un prompt à Gemini et récupérer sa réponse."""

    # 1. Récupérer la clé API
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError(
            "La variable GEMINI_API_KEY est manquante."
        )

    # 2. Créer le client Gemini
    
    
    
    client = genai.Client(
        api_key=api_key,
        http_options=types.HttpOptions(
            timeout=60000,
            retry_options=types.HttpRetryOptions(
                attempts=2,
                initial_delay=3,
                exp_base=2,
                http_status_codes=[503]
            )
        )
    )


    # 3. Envoyer le prompt
    
    interaction = client.interactions.create(
        model="gemini-3.5-flash-lite",
        input=prompt
    )

    # 4. Récupérer la réponse
    reponse = interaction.output_text

    if not reponse or not reponse.strip():
        raise ValueError(
            "Gemini n'a retourné aucune réponse."
        )

    return reponse.strip()
