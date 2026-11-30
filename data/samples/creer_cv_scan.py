
import pymupdf
from pathlib import Path

# 1. Définir le chemin du PDF final
sortie = Path("data/samples/cv_scan_test.pdf")

# 2. Créer un PDF contenant du texte
with pymupdf.open() as document:

    page = document.new_page()

    lignes = [
        "CV TEST - DONNEES FICTIVES",
        "Nom : Amine Test",
        "Formation : Ingenieur Informatique",
        "Competences : Python, SQL, Machine Learning",
        "Experience : Data Analyst",
        "Projet : Classification de donnees"
    ]

    for i, ligne in enumerate(lignes):
        page.insert_text(
            (50, 80 + i * 40),
            ligne,
            fontsize=14
        )

    # 3. Convertir la page en image
    
    image = page.get_pixmap(
        dpi=150,
        colorspace=pymupdf.csGRAY,
        alpha=False
    ).tobytes("png")


# 4. Créer un nouveau PDF contenant uniquement l'image
with pymupdf.open() as pdf_scan:

    page = pdf_scan.new_page()
    page.insert_image(page.rect, stream=image)

    pdf_scan.save(str(sortie))

print("PDF scanne fictif cree avec succes !")
print("Fichier :", sortie)
