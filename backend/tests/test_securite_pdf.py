
import pymupdf

from fastapi.testclient import TestClient
from unittest.mock import patch

from backend.app.main import app, MAX_FILE_SIZE

from backend.app.services.pdf_extractor import MAX_PDF_PAGES


client = TestClient(app)


def creer_pdf(nombre_pages=1, protege=False):

    with pymupdf.open() as document:

        for _ in range(nombre_pages):

            page = document.new_page()

            page.insert_text(
                (50, 50),
                "Competences : Python, SQL"
            )

        if protege:

            return document.tobytes(
                encryption=pymupdf.PDF_ENCRYPT_AES_256,
                owner_pw="proprietaire_test",
                user_pw="mot_de_passe_test"
            )

        return document.tobytes()


def envoyer_pdf(nom, contenu):

    return client.post(
        "/cv/upload",
        files={
            "file": (
                nom,
                contenu,
                "application/pdf"
            )
        }
    )


# Test 1 : extension non autorisee

reponse = envoyer_pdf(
    "cv.txt",
    b"Python SQL"
)

assert reponse.status_code == 400

print("Test 1 : extension invalide - OK")


# Test 2 : fausse signature PDF

reponse = envoyer_pdf(
    "cv.pdf",
    b"Ceci n'est pas un PDF"
)

assert reponse.status_code == 400

print("Test 2 : fausse signature PDF - OK")


# Test 3 : PDF corrompu

reponse = envoyer_pdf(
    "cv_corrompu.pdf",
    b"%PDF-1.7\nContenu corrompu"
)

assert reponse.status_code == 400

print("Test 3 : PDF corrompu - OK")


# Test 4 : fichier trop volumineux

pdf_volumineux = (
    b"%PDF-1.7\n"
    + b"A" * MAX_FILE_SIZE
)

reponse = envoyer_pdf(
    "cv_volumineux.pdf",
    pdf_volumineux
)

assert reponse.status_code == 413

print("Test 4 : fichier trop volumineux - OK")


# Test 5 : PDF protege par mot de passe

reponse = envoyer_pdf(
    "cv_protege.pdf",
    creer_pdf(protege=True)
)

assert reponse.status_code == 400

print("Test 5 : PDF protege - OK")


# Test 6 : nombre de pages trop important

reponse = envoyer_pdf(
    "cv_trop_long.pdf",
    creer_pdf(MAX_PDF_PAGES + 1)
)

assert reponse.status_code == 400

print("Test 6 : nombre de pages excessif - OK")


# Test 7 : PDF valide

pdf_valide = creer_pdf()

reponse = envoyer_pdf(
    "cv_valide.pdf",
    pdf_valide
)

assert reponse.status_code == 200

print("Test 7 : PDF valide accepte - OK")


# Test 8 : mode de generation invalide

texte_offre = """
Developpeur Python

Competences obligatoires :
- Python
- SQL
"""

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
            "texte_offre": texte_offre,
            "mode_questions": "invalide"
        }
    )

    assert reponse.status_code == 400

    assert "Mode invalide" in reponse.json()["detail"]

    mock_gemini.assert_not_called()

print("Test 8 : mode de generation invalide - OK")


# Bilan

print("\n=== BILAN DE SECURITE ===")
print("Tests reussis : 8/8")
print("Aucun appel reel a Gemini.")
