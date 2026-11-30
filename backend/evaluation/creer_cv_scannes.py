
from pathlib import Path

import pymupdf


# 1. Definir les chemins
RACINE = Path(__file__).resolve().parents[2]

DOSSIER_EVALUATION = RACINE / "data" / "evaluation"

DOSSIER_CV = DOSSIER_EVALUATION / "cv"

DOSSIER_SCANNES = DOSSIER_EVALUATION / "cv_scannes"

DOSSIER_SCANNES.mkdir(parents=True, exist_ok=True)


# 2. Definir la resolution des images
DPI = 300


# 3. Recuperer les CV numeriques
fichiers_pdf = sorted(DOSSIER_CV.glob("*.pdf"))

nombre_cv = 0


# 4. Convertir chaque CV en PDF scanne
for chemin_pdf in fichiers_pdf:

    document_original = pymupdf.open(chemin_pdf)

    document_scanne = pymupdf.open()

    for page in document_original:

        # Convertir la page en image
        image = page.get_pixmap(
            dpi=DPI,
            alpha=False
        )

        # Creer une nouvelle page de meme taille
        nouvelle_page = document_scanne.new_page(
            width=page.rect.width,
            height=page.rect.height
        )

        # Inserer uniquement l'image
        nouvelle_page.insert_image(
            nouvelle_page.rect,
            pixmap=image
        )

    # Enregistrer le nouveau PDF
    chemin_scanne = DOSSIER_SCANNES / chemin_pdf.name

    document_scanne.save(
        str(chemin_scanne),
        deflate=True
    )

    document_original.close()
    document_scanne.close()

    # 5. Verifier l'absence de texte extractible
    with pymupdf.open(chemin_scanne) as document:

        texte = "\n".join(
            page.get_text()
            for page in document
        ).strip()

        assert texte == "", (
            f"Le PDF contient encore du texte : "
            f"{chemin_pdf.name}"
        )

    nombre_cv += 1

    print("CV scanne cree :", chemin_pdf.name)

    print("Texte directement extractible : Non")

    print(
        f"Taille : "
        f"{chemin_scanne.stat().st_size / 1024:.2f} Ko"
    )

    print("---")


# 6. Afficher le bilan
print("\n=== DATASET OCR ===")

print("Nombre de CV scannes :", nombre_cv)

print("Resolution :", DPI, "DPI")

print("Dossier :", DOSSIER_SCANNES)

print("\nDataset OCR cree avec succes !")
