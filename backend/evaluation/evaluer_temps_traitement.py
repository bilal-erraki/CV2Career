
import json
import time

from pathlib import Path
from statistics import mean, median

from backend.app.services.pdf_extractor import (
    extraire_texte_pdf,
    extraire_liens_pdf
)

from backend.app.services.cv_analyzer import (
    construire_profil_candidat
)

from backend.app.services.offre_parser import (
    construire_offre_depuis_texte
)

from backend.app.services.matching import (
    comparer_candidat_offre
)

from backend.app.services.questions_entretien import (
    generer_questions_entretien,
    personnaliser_questions_projets,
    personnaliser_questions_experiences
)


# 1. Definir les chemins

RACINE = Path(__file__).resolve().parents[2]

DOSSIER = RACINE / "data" / "evaluation"

NOMBRE_REPETITIONS = 3


# 2. Definir les datasets

datasets = {
    "developpement_numerique": (
        DOSSIER / "cv"
    ),

    "test_independant": (
        DOSSIER / "test_independant" / "cv"
    ),

    "cv_scannes": (
        DOSSIER / "cv_scannes"
    )
}


# 3. Utiliser la meme offre pour toutes les mesures

texte_offre = (
    DOSSIER / "offres" / "offre_01.txt"
).read_text(encoding="utf-8")


# 4. Mesurer une execution complete

def mesurer_pipeline(contenu_pdf, texte_offre):

    temps = {}

    debut_total = time.perf_counter()


    # A. Extraction PDF et OCR

    debut = time.perf_counter()

    texte, nombre_pages, pages_ocr, pages_sans_texte = (
        extraire_texte_pdf(contenu_pdf)
    )

    liens = extraire_liens_pdf(contenu_pdf)

    temps["extraction_pdf"] = (
        time.perf_counter() - debut
    )


    # B. Construction du profil

    debut = time.perf_counter()

    profil = construire_profil_candidat(
        texte,
        liens
    )

    temps["analyse_cv"] = (
        time.perf_counter() - debut
    )


    # C. Analyse de l'offre

    debut = time.perf_counter()

    offre = construire_offre_depuis_texte(
        texte_offre
    )

    temps["analyse_offre"] = (
        time.perf_counter() - debut
    )


    # D. Calcul du matching

    debut = time.perf_counter()

    matching = comparer_candidat_offre(
        profil["competences"],
        offre
    )

    temps["matching"] = (
        time.perf_counter() - debut
    )


    # E. Generation classique

    debut = time.perf_counter()

    questions = generer_questions_entretien(
        matching,
        nombre_questions=4
    )

    questions = personnaliser_questions_projets(
        questions,
        profil
    )

    questions = personnaliser_questions_experiences(
        questions,
        profil
    )

    for question in questions:
        question.setdefault("source", "generique")

    temps["questions_classiques"] = (
        time.perf_counter() - debut
    )


    # F. Temps total du pipeline

    temps["total"] = (
        time.perf_counter() - debut_total
    )

    return {
        "nombre_pages": nombre_pages,
        "ocr_utilise": bool(pages_ocr),
        "nombre_competences": len(profil["competences"]),
        "nombre_questions": len(questions),
        "temps": temps
    }


# 5. Initialiser les resultats

resultats = []


# 6. Evaluer chaque dataset

for nom_dataset, dossier_cv in datasets.items():

    fichiers = sorted(
        dossier_cv.glob("*.pdf")
    )

    if not fichiers:

        raise ValueError(
            f"Aucun PDF trouve dans {dossier_cv}"
        )

    print("\n" + "=" * 70)

    print("Dataset :", nom_dataset)

    print("Nombre de PDF :", len(fichiers))


    for chemin_cv in fichiers:

        contenu_pdf = chemin_cv.read_bytes()

        print("\nCV :", chemin_cv.name)


        # Effectuer trois mesures

        for repetition in range(
            1,
            NOMBRE_REPETITIONS + 1
        ):

            resultat = mesurer_pipeline(
                contenu_pdf,
                texte_offre
            )

            resultat["dataset"] = nom_dataset

            resultat["fichier"] = chemin_cv.name

            resultat["repetition"] = repetition

            resultats.append(resultat)

            print(
                f"Repetition {repetition} | "
                f"OCR : {resultat['ocr_utilise']} | "
                f"Total : "
                f"{resultat['temps']['total']:.6f} s"
            )


# 7. Definir les etapes mesurees

etapes = [
    "extraction_pdf",
    "analyse_cv",
    "analyse_offre",
    "matching",
    "questions_classiques",
    "total"
]


# 8. Calculer les statistiques par dataset

print("\n" + "=" * 70)

print("=== EVALUATION DES TEMPS DE TRAITEMENT ===")

print("Nombre total d'executions :", len(resultats))

for nom_dataset in datasets:

    mesures = [
        resultat
        for resultat in resultats
        if resultat["dataset"] == nom_dataset
    ]

    print("\n--- DATASET :", nom_dataset, "---")

    print("Executions :", len(mesures))

    print(
        "Executions avec OCR :",
        sum(
            resultat["ocr_utilise"]
            for resultat in mesures
        )
    )


    for etape in etapes:

        valeurs = [
            resultat["temps"][etape]
            for resultat in mesures
        ]

        print(f"\nEtape : {etape}")

        print(f"Moyenne : {mean(valeurs):.6f} s")

        print(f"Mediane : {median(valeurs):.6f} s")

        print(f"Minimum : {min(valeurs):.6f} s")

        print(f"Maximum : {max(valeurs):.6f} s")


# 9. Comparer le temps numerique et OCR

temps_numerique = [
    resultat["temps"]["extraction_pdf"]
    for resultat in resultats
    if resultat["dataset"] == "developpement_numerique"
]

temps_ocr = [
    resultat["temps"]["extraction_pdf"]
    for resultat in resultats
    if resultat["dataset"] == "cv_scannes"
]

facteur = (
    mean(temps_ocr) / mean(temps_numerique)
)

print("\n--- IMPACT DE L'OCR ---")

print(
    f"Extraction numerique moyenne : "
    f"{mean(temps_numerique):.6f} s"
)

print(
    f"Extraction OCR moyenne : "
    f"{mean(temps_ocr):.6f} s"
)

print(
    f"Facteur de ralentissement : "
    f"{facteur:.2f}x"
)


# 10. Enregistrer les resultats

dossier_resultats = (
    DOSSIER / "temps_traitement"
)

dossier_resultats.mkdir(
    parents=True,
    exist_ok=True
)

chemin_resultats = (
    dossier_resultats / "resultats_temps.json"
)

with chemin_resultats.open(
    "w",
    encoding="utf-8"
) as fichier:

    json.dump(
        resultats,
        fichier,
        ensure_ascii=False,
        indent=4
    )

print("\nResultats enregistres dans :")

print(chemin_resultats)

print("\nEvaluation terminee !")
