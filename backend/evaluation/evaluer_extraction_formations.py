
from pathlib import Path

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


# 2. Definir les formations attendues
annotations = {
    "cv_01_ia.pdf": {
        "intitule": "Ecole Alpha - Cycle ingenieur IA",
        "periode": "2023 - 2026"
    },

    "cv_02_data_analyst.pdf": {
        "intitule": "Universite Beta - Master Data Science",
        "periode": "2022 - 2024"
    },

    "cv_03_backend.pdf": {
        "intitule": "Ecole Gamma - Informatique",
        "periode": "2022 - 2025"
    },

    "cv_04_ml_engineer.pdf": {
        "intitule": (
            "Universite Delta - Master Intelligence Artificielle"
        ),
        "periode": "2023 - 2025"
    },

    "cv_05_sans_competences.pdf": {
        "intitule": "Universite Epsilon - Informatique",
        "periode": "2022 - 2025"
    }
}


# 3. Normaliser les textes avant comparaison
def normaliser(texte):

    texte = str(texte or "").lower().strip()

    texte = texte.replace("–", "-")
    texte = texte.replace("—", "-")

    return " ".join(texte.split())


# 4. Initialiser les compteurs
total_tp = 0
total_fp = 0
total_fn = 0

intitules_corrects = 0
periodes_correctes = 0
cv_exacts = 0


# 5. Evaluer chaque CV
for nom_fichier, attendue in annotations.items():

    chemin_pdf = DOSSIER_CV / nom_fichier

    contenu_pdf = chemin_pdf.read_bytes()

    texte, _, _, _ = extraire_texte_pdf(contenu_pdf)

    liens_pdf = extraire_liens_pdf(contenu_pdf)

    profil = construire_profil_candidat(
        texte,
        liens_pdf
    )

    formations = profil["formations"]

    # Construire l'ensemble de reference
    ensemble_attendu = {
        (
            normaliser(attendue["intitule"]),
            normaliser(attendue["periode"])
        )
    }

    # Construire l'ensemble extrait
    ensemble_extrait = {
        (
            normaliser(formation.get("intitule")),
            normaliser(formation.get("periode"))
        )
        for formation in formations
    }

    # Calculer les vrais et faux positifs
    tp = ensemble_attendu & ensemble_extrait
    fp = ensemble_extrait - ensemble_attendu
    fn = ensemble_attendu - ensemble_extrait

    total_tp += len(tp)
    total_fp += len(fp)
    total_fn += len(fn)

    # Verifier les intitules
    if any(
        normaliser(formation.get("intitule"))
        == normaliser(attendue["intitule"])
        for formation in formations
    ):
        intitules_corrects += 1

    # Verifier les periodes
    if any(
        normaliser(formation.get("periode"))
        == normaliser(attendue["periode"])
        for formation in formations
    ):
        periodes_correctes += 1

    # Verifier la correspondance exacte
    if ensemble_attendu == ensemble_extrait:
        cv_exacts += 1

    # Afficher les resultats
    print("\n" + "=" * 60)

    print("CV :", nom_fichier)

    print("Formation attendue :", attendue)

    print("Formations extraites :", formations)

    print("TP :", len(tp))
    print("FP :", len(fp))
    print("FN :", len(fn))


# 6. Calculer les metriques globales
precision = (
    total_tp / (total_tp + total_fp)
    if total_tp + total_fp > 0
    else 0.0
)

rappel = (
    total_tp / (total_tp + total_fn)
    if total_tp + total_fn > 0
    else 0.0
)

f1 = (
    2 * precision * rappel / (precision + rappel)
    if precision + rappel > 0
    else 0.0
)

nombre_cv = len(annotations)


# 7. Afficher le bilan
print("\n" + "=" * 60)

print("=== EVALUATION DES FORMATIONS ===")

print("Nombre de CV :", nombre_cv)

print("Total TP :", total_tp)
print("Total FP :", total_fp)
print("Total FN :", total_fn)

print(f"\nPrecision : {precision:.4f}")
print(f"Rappel : {rappel:.4f}")
print(f"F1-score : {f1:.4f}")

print(
    f"\nIntitules corrects : "
    f"{intitules_corrects}/{nombre_cv}"
)

print(
    f"Periodes correctes : "
    f"{periodes_correctes}/{nombre_cv}"
)

print(
    f"CV parfaitement extraits : "
    f"{cv_exacts}/{nombre_cv}"
)

print(
    f"Taux de correspondance exacte : "
    f"{cv_exacts / nombre_cv * 100:.2f} %"
)

print("\nEvaluation terminee !")
