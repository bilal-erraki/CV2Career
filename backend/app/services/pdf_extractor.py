import os
from pathlib import Path

import pymupdf
from dotenv import load_dotenv


# Racine du projet
RACINE_PROJET = Path(__file__).resolve().parents[3]


# Charger la configuration locale
load_dotenv(RACINE_PROJET / ".env")


# Chemin vers les donnees linguistiques de Tesseract
TESSDATA_PATH = os.getenv("TESSDATA_PATH") or None

MAX_PDF_PAGES = 10


def extraire_texte_pdf(contenu: bytes) -> tuple[str, int, list[int], list[int]]:

    try:
        with pymupdf.open(stream=contenu, filetype="pdf") as document:

            if document.needs_pass:
                raise ValueError("PDF protégé par un mot de passe.")
            
            # Limiter le nombre de pages du PDF
            if len(document) > MAX_PDF_PAGES:
                raise ValueError(
                    f"Le PDF ne doit pas dépasser "
                    f"{MAX_PDF_PAGES} pages."
                )
            
            textes = []
            pages_ocr = []
            pages_sans_texte = []

            for numero, page in enumerate(document, start=1):

                # Étape 1 : extraction classique
                texte = page.get_text("text", sort=True).strip()

                # Étape 2 : OCR si aucun texte n'est extrait
                if not texte:
                    pages_ocr.append(numero)

                    texte_ocr = page.get_textpage_ocr(
                        language="fra+eng",
                        dpi=200,
                        full=True,
                        tessdata=TESSDATA_PATH
                    )

                    texte = page.get_text(
                        "text",
                        textpage=texte_ocr
                    ).strip()

                # Étape 3 : détecter les pages toujours vides
                if not texte:
                    pages_sans_texte.append(numero)

                textes.append(texte)

            texte_complet = "\n".join(textes).strip()

            return (
                texte_complet,
                len(document),
                pages_ocr,
                pages_sans_texte
            )

    except pymupdf.FileDataError as erreur:
        raise ValueError("Le PDF est illisible ou corrompu.") from erreur


def extraire_liens_pdf(contenu: bytes) -> list[str]:

    liens = []

    with pymupdf.open(stream=contenu, filetype="pdf") as document:

        for page in document:

            for lien in page.get_links():

                if lien.get("kind") == pymupdf.LINK_URI:

                    url = lien.get("uri", "")

                    if isinstance(url, str) and url.startswith(
                        ("https://", "http://")
                    ):
                        liens.append(url)

    return list(dict.fromkeys(liens))
