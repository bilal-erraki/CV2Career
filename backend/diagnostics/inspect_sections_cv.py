
from pathlib import Path
import json
from backend.app.services.formation_parser import extraire_formations
from backend.app.services.experience_parser import extraire_experiences
from backend.app.services.project_parser import extraire_projets

from backend.app.services.pdf_extractor import extraire_texte_pdf
from backend.app.services.sections_parser import (
    extraire_sections,
    normaliser_titre,
    TITRES_SECTIONS
)


# 1. Demander le chemin du CV
chemin = input("Chemin de votre CV PDF : ").strip().strip('"')

fichier = Path(chemin)

if not fichier.is_file():
    raise SystemExit("Erreur : fichier introuvable.")


# 2. Extraire le texte du PDF
contenu = fichier.read_bytes()

texte, nb_pages, pages_ocr, pages_vides = extraire_texte_pdf(contenu)

print("\n=== EXTRACTION PDF ===")
print("Pages :", nb_pages)
print("Caracteres :", len(texte))
print("Pages OCR :", pages_ocr)


# 3. Identifier les titres reconnus
print("\n=== TITRES RECONNUS ===")

titres_reconnus = []

for ligne in texte.splitlines():
    titre = normaliser_titre(ligne)

    for categorie, titres in TITRES_SECTIONS.items():
        if titre in titres:
            titres_reconnus.append((categorie, titre))

if titres_reconnus:
    for categorie, titre in titres_reconnus:
        print(f"{categorie} : {titre}")
else:
    print("Aucun titre reconnu.")


# 4. Extraire les sections
sections = extraire_sections(texte)

print("\n=== RESULTATS SEGMENTATION ===")

for nom, contenu_section in sections.items():

    lignes = [
        ligne for ligne in contenu_section.splitlines()
        if ligne.strip()
    ]

    print(f"{nom} : {len(lignes)} lignes")
    print(f"          {len(contenu_section)} caracteres")


# 5. Afficher le contenu des sections pour verification

print("\n=== VERIFICATION DU CONTENU ===")

for nom, contenu_section in sections.items():

    print(f"\n--- {nom.upper()} ---")

    if contenu_section:
        print(contenu_section)
    else:
        print("Section vide")


# 6. Extraire les formations structurees

print("\n=== FORMATIONS STRUCTUREES ===")

# Recuperer le texte de la section Formation
texte_formations = sections["formations"]

# Extraire les informations
formations = extraire_formations(texte_formations)

# Afficher les resultats au format JSON
print(json.dumps(
    formations,
    ensure_ascii=False,
    indent=2
))

print("\nNombre de formations :", len(formations))


# 7. Extraire les experiences professionnelles

print("\n=== EXPERIENCES STRUCTUREES ===")

texte_experiences = sections["experiences"]

experiences = extraire_experiences(texte_experiences)

for numero, experience in enumerate(experiences, start=1):

    print(f"\n--- EXPERIENCE {numero} ---")

    print("Entreprise :", experience["entreprise"])
    print("Poste :", experience["poste"])
    print("Periode :", experience["periode"])
    print("Localisation :", experience["localisation"])

    print("Details :", experience["details"])

    print("Nombre de missions :", len(experience["missions"]))

    for i, mission in enumerate(experience["missions"], start=1):
        print(f"Mission {i} : {mission}")

print("\nNombre total d'experiences :", len(experiences))


# 8. Extraire les projets du CV

print("\n=== PROJETS STRUCTURES ===")

texte_projets = sections["projets"]

projets = extraire_projets(texte_projets)

for numero, projet in enumerate(projets, start=1):

    print(f"\n--- PROJET {numero} ---")

    print("Nom :", projet["nom"])
    print("Annee :", projet["annee"])
    print("Technologies :", projet["technologies"])
    print("Details :", projet["details"])

    print("Nombre de realisations :", len(projet["realisations"]))

    for i, realisation in enumerate(projet["realisations"], start=1):
        print(f"Realisation {i} : {realisation}")

print("\nNombre total de projets :", len(projets))
