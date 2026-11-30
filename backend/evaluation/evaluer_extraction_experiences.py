
from pathlib import Path
from collections import Counter

from backend.app.services.pdf_extractor import (
    extraire_texte_pdf,
    extraire_liens_pdf
)

from backend.app.services.cv_analyzer import (
    construire_profil_candidat
)


# 1. Definir le dossier des CV
RACINE = Path(__file__).resolve().parents[2]

DOSSIER_CV = RACINE / "data" / "evaluation" / "cv"


# 2. Definir les annotations de reference
annotations = {

    "cv_01_ia.pdf": [
        {
            "entreprise": "Entreprise Alpha",
            "poste": "Stagiaire IA",
            "periode": "2025 - 2026",
            "missions": [
                "Developpement de modeles de classification."
            ]
        }
    ],

    "cv_02_data_analyst.pdf": [
        {
            "entreprise": "Entreprise Beta",
            "poste": "Data Analyst",
            "periode": "2024 - 2026",
            "missions": [
                "Analyse des donnees et creation de rapports."
            ]
        }
    ],

    "cv_03_backend.pdf": [
        {
            "entreprise": "Entreprise Gamma",
            "poste": "Developpeur Backend",
            "periode": "2025 - 2026",
            "missions": [
                "Developpement et maintenance des API."
            ]
        }
    ],

    "cv_04_ml_engineer.pdf": [],

    "cv_05_sans_competences.pdf": [
        {
            "entreprise": "Entreprise Epsilon",
            "poste": "Stagiaire",
            "periode": "2025 - 2026",
            "missions": [
                "Participation a un projet utilisant Python.",
                "Decouverte des outils Git et Docker."
            ]
        }
    ]
}


# 3. Normaliser les textes
def normaliser(texte):

    texte = str(texte or "").lower().strip()

    texte = texte.replace("–", "-")
    texte = texte.replace("—", "-")

    return " ".join(texte.split())


def normaliser_mission(mission):

    mission = normaliser(mission)

    return mission.lstrip("-•* ").strip()


# 4. Representer une experience
def representer_experience(experience, avec_missions=False):

    resultat = (
        normaliser(experience.get("entreprise")),
        normaliser(experience.get("poste")),
        normaliser(experience.get("periode"))
    )

    if avec_missions:

        missions = tuple(sorted(
            normaliser_mission(mission)
            for mission in experience.get("missions", [])
        ))

        resultat = resultat + (missions,)

    return resultat


# 5. Calculer les TP, FP et FN
def comparer(attendues, extraites):

    attendues = Counter(attendues)

    extraites = Counter(extraites)

    tp = sum((attendues & extraites).values())

    fp = sum((extraites - attendues).values())

    fn = sum((attendues - extraites).values())

    return tp, fp, fn


# 6. Calculer les metriques
def calculer_metriques(tp, fp, fn):

    precision = tp / (tp + fp) if tp + fp else 0.0

    rappel = tp / (tp + fn) if tp + fn else 0.0

    f1 = (
        2 * precision * rappel / (precision + rappel)
        if precision + rappel
        else 0.0
    )

    return precision, rappel, f1


# 7. Initialiser les compteurs
total_tp = 0
total_fp = 0
total_fn = 0

total_tp_complet = 0
total_fp_complet = 0
total_fn_complet = 0

cv_exacts = 0


# 8. Evaluer les CV
for nom_fichier, attendues in annotations.items():

    chemin_pdf = DOSSIER_CV / nom_fichier

    contenu_pdf = chemin_pdf.read_bytes()

    texte, _, _, _ = extraire_texte_pdf(contenu_pdf)

    liens_pdf = extraire_liens_pdf(contenu_pdf)

    profil = construire_profil_candidat(
        texte,
        liens_pdf
    )

    extraites = profil["experiences"]

    # Niveau 1 : entreprise, poste et periode
    reference = [
        representer_experience(exp)
        for exp in attendues
    ]

    predictions = [
        representer_experience(exp)
        for exp in extraites
    ]

    tp, fp, fn = comparer(
        reference,
        predictions
    )

    total_tp += tp
    total_fp += fp
    total_fn += fn

    # Niveau 2 : ajouter les missions
    reference_complete = [
        representer_experience(exp, avec_missions=True)
        for exp in attendues
    ]

    predictions_completes = [
        representer_experience(exp, avec_missions=True)
        for exp in extraites
    ]

    tp_c, fp_c, fn_c = comparer(
        reference_complete,
        predictions_completes
    )

    total_tp_complet += tp_c
    total_fp_complet += fp_c
    total_fn_complet += fn_c

    if fp_c == 0 and fn_c == 0:
        cv_exacts += 1

    # Afficher les resultats
    print("\n" + "=" * 60)

    print("CV :", nom_fichier)

    print("\nExperiences attendues :")

    for experience in attendues:
        print(experience)

    print("\nExperiences extraites :")

    for experience in extraites:
        print(experience)

    print("\nIdentification :")

    print("TP :", tp, "| FP :", fp, "| FN :", fn)

    print("\nExtraction complete :")

    print("TP :", tp_c, "| FP :", fp_c, "| FN :", fn_c)


# 9. Calculer les metriques globales
precision, rappel, f1 = calculer_metriques(
    total_tp,
    total_fp,
    total_fn
)

precision_c, rappel_c, f1_c = calculer_metriques(
    total_tp_complet,
    total_fp_complet,
    total_fn_complet
)


# 10. Afficher le bilan
print("\n" + "=" * 60)

print("=== EVALUATION DES EXPERIENCES ===")

print("Nombre de CV :", len(annotations))

print("\n--- Identification des experiences ---")

print("Total TP :", total_tp)
print("Total FP :", total_fp)
print("Total FN :", total_fn)

print(f"Precision : {precision:.4f}")
print(f"Rappel : {rappel:.4f}")
print(f"F1-score : {f1:.4f}")


print("\n--- Extraction complete avec missions ---")

print("Total TP :", total_tp_complet)
print("Total FP :", total_fp_complet)
print("Total FN :", total_fn_complet)

print(f"Precision : {precision_c:.4f}")
print(f"Rappel : {rappel_c:.4f}")
print(f"F1-score : {f1_c:.4f}")


print(
    f"\nCV parfaitement extraits : "
    f"{cv_exacts}/{len(annotations)}"
)

print(
    f"Taux de correspondance exacte : "
    f"{cv_exacts / len(annotations) * 100:.2f} %"
)

print("\nEvaluation terminee !")
