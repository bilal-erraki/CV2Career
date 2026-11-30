
import pymupdf

from fastapi.testclient import TestClient
from unittest.mock import patch

from backend.app.main import app

from backend.app.services.pdf_extractor import (
    MAX_PDF_PAGES
)


client = TestClient(app)


# 1. Creer un PDF synthetique

def creer_pdf(nombre_pages):

    with pymupdf.open() as document:

        for _ in range(nombre_pages):

            page = document.new_page()

            page.insert_text(
                (50, 50),
                "Competences : Python, SQL"
            )

        return document.tobytes()


pdf_valide = creer_pdf(1)

pdf_trop_long = creer_pdf(
    MAX_PDF_PAGES + 1
)


# 2. Verifier le rejet d'un PDF trop long

reponse = client.post(
    "/cv/upload",
    files={
        "file": (
            "cv_trop_long.pdf",
            pdf_trop_long,
            "application/pdf"
        )
    }
)

assert reponse.status_code == 400
assert "pages" in reponse.json()["detail"]

print("Test 1 : limite du nombre de pages - OK")


# 3. Verifier une offre vide

reponse = client.post(
    "/matching/texte",
    json={
        "competences_candidat": ["python"],
        "texte_offre": "   "
    }
)

assert reponse.status_code == 400

print("Test 2 : offre vide - OK")


# 4. Verifier une offre trop longue

offre_longue = "A" * 20_001

reponse = client.post(
    "/matching/texte",
    json={
        "competences_candidat": ["python"],
        "texte_offre": offre_longue
    }
)

assert reponse.status_code == 400

print("Test 3 : offre trop longue - OK")


# 5. Verifier la route matching PDF

reponse = client.post(
    "/matching/pdf",
    files={
        "file": (
            "cv.pdf",
            pdf_valide,
            "application/pdf"
        )
    },
    data={
        "texte_offre": offre_longue
    }
)

assert reponse.status_code == 400

print("Test 4 : limite offre matching PDF - OK")


# 6. Verifier la route entretien PDF
# Sans effectuer d'appel reel a Gemini

with patch(
    "backend.app.main.generer_questions_llm"
) as mock_gemini:

    reponse = client.post(
        "/entretien/pdf",
        files={
            "file": (
                "cv.pdf",
                pdf_valide,
                "application/pdf"
            )
        },
        data={
            "texte_offre": offre_longue,
            "mode_questions": "gemini"
        }
    )

    assert reponse.status_code == 400

    mock_gemini.assert_not_called()

print("Test 5 : protection avant appel Gemini - OK")


# 7. Verifier un PDF normal

reponse = client.post(
    "/cv/upload",
    files={
        "file": (
            "cv.pdf",
            pdf_valide,
            "application/pdf"
        )
    }
)

assert reponse.status_code == 200

print("Test 6 : PDF valide toujours accepte - OK")


print("\n=== BILAN ===")
print("Tests reussis : 6/6")
print("Aucun appel reel a Gemini.")
