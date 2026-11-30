
from unittest.mock import patch

import pymupdf as fitz
from fastapi.testclient import TestClient

from backend.app.main import app


client = TestClient(app)


# 1. Creer un CV PDF fictif
document = fitz.open()
page = document.new_page()

page.insert_text(
    (72, 72),
    "COMPETENCES\nPython, SQL",
    fontsize=12
)

contenu_pdf = document.tobytes()
document.close()


# 2. Creer une offre fictive
texte_offre = """
Data Scientist Junior

Nous recherchons un Data Scientist.

Competences obligatoires
Python, SQL
"""


# 3. Simuler une erreur Gemini
print("\n=== TEST FALLBACK GEMINI ===")

with patch(
    "backend.app.main.generer_questions_llm",
    side_effect=ValueError("Erreur Gemini simulee")
) as gemini_simule:

    reponse = client.post(
        "/entretien/pdf",
        files={
            "file": (
                "cv_fictif.pdf",
                contenu_pdf,
                "application/pdf"
            )
        },
        data={
            "texte_offre": texte_offre,
            "mode_questions": "gemini"
        }
    )

    # Verifier que la route a tente Gemini
    gemini_simule.assert_called_once()


# 4. Verifier la reponse
assert reponse.status_code == 200, reponse.text

resultat = reponse.json()

print("Code HTTP :", reponse.status_code)
print("Methode :", resultat["methode_questions"])
print("Fallback :", resultat["fallback_utilise"])
print("Questions :", resultat["nombre_questions"])


# 5. Verifier le fallback
assert resultat["methode_questions"] == "classique"

assert resultat["fallback_utilise"] is True

assert resultat["nombre_questions"] > 0

assert len(resultat["questions"]) == resultat[
    "nombre_questions"
]


print("\nTest du fallback reussi !")
