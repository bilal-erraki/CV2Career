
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
            "nom": "Classification d'images",
            "annee": "2026",
            "realisations": [
                "Developpement d'un modele de Deep Learning."
            ]
        }
    ],

    "cv_02_data_analyst.pdf": [],

    "cv_03_backend.pdf": [],

    "cv_04_ml_engineer.pdf": [
        {
            "nom": "Prediction des ventes",
            "annee": "2025",
            "realisations": [
                "Developpement d'un modele predictif."
            ]
        }
    ],

    "cv_05_sans_competences.pdf": []
}


# 3. Normaliser les textes
def normaliser(texte):

    texte = str(texte or "").lower().strip()

    texte = texte.replace("–", "-")
    texte = texte.replace("—", "-")

    return " ".join(texte.split())


def normaliser_realisation(realisation):

    realisation = normaliser(realisation)

    return realisation.lstrip("-•* ").strip()


# 4. Representer un projet
def representer_projet(projet, avec_realisations=False):

    resultat = (
        normaliser(projet.get("nom")),
        normaliser(projet.get("annee"))
    )

    if avec_realisations:

        realisations = tuple(sorted(
            normaliser_realisation(realisation)
            for realisation in projet.get("realisations", [])
        ))

        resultat = resultat + (realisations,)

    return resultat


# 5. Comparer les annotations et les predictions
def comparer(attendus, extraits):

    attendus = Counter(attendus)

    extraits = Counter(extraits)

    tp = sum((attendus & extraits).values())

    fp = sum((extraits - attendus).values())

    fn = sum((attendus - extraits).values())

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


# 8. Evaluer chaque CV
for nom_fichier, attendus in annotations.items():

    chemin_pdf = DOSSIER_CV / nom_fichier

    contenu_pdf = chemin_pdf.read_bytes()

    texte, _, _, _ = extraire_texte_pdf(contenu_pdf)

    liens_pdf = extraire_liens_pdf(contenu_pdf)

    profil = construire_profil_candidat(
        texte,
        liens_pdf
    )

    extraits = profil["projets"]

    # Niveau 1 : nom et annee
    reference = [
        representer_projet(projet)
        for projet in attendus
    ]

    predictions = [
        representer_projet(projet)
        for projet in extraits
    ]

    tp, fp, fn = comparer(
        reference,
        predictions
    )

    total_tp += tp
    total_fp += fp
    total_fn += fn

    # Niveau 2 : nom, annee et realisations
    reference_complete = [
        representer_projet(
            projet,
            avec_realisations=True
        )
        for projet in attendus
    ]

    predictions_completes = [
        representer_projet(
            projet,
            avec_realisations=True
        )
        for projet in extraits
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

    print("\nProjets attendus :", attendus)

    print("\nProjets extraits :", extraits)

    print("\nIdentification :")
    print("TP :", tp, "| FP :", fp, "| FN :", fn)

    print("\nExtraction avec realisations :")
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


# 10. Afficher le bilan global
print("\n" + "=" * 60)

print("=== EVALUATION DES PROJETS ===")

print("Nombre de CV :", len(annotations))

print("\n--- Identification des projets ---")

print("Total TP :", total_tp)
print("Total FP :", total_fp)
print("Total FN :", total_fn)

print(f"Precision : {precision:.4f}")
print(f"Rappel : {rappel:.4f}")
print(f"F1-score : {f1:.4f}")


print("\n--- Extraction avec realisations ---")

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
