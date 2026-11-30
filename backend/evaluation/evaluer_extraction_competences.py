
import json
from pathlib import Path

from backend.app.services.pdf_extractor import (
    extraire_texte_pdf,
    extraire_liens_pdf
)

from backend.app.services.cv_analyzer import (
    construire_profil_candidat
)


# 1. Definir les chemins
RACINE = Path(__file__).resolve().parents[2]

DOSSIER_EVALUATION = RACINE / "data" / "evaluation"

DOSSIER_CV = DOSSIER_EVALUATION / "cv"

CHEMIN_ANNOTATIONS = (
    DOSSIER_EVALUATION / "annotations.json"
)


# 2. Charger les annotations de reference
with CHEMIN_ANNOTATIONS.open(
    "r",
    encoding="utf-8"
) as fichier:

    annotations = json.load(fichier)


# 3. Initialiser les compteurs globaux
total_tp = 0
total_fp = 0
total_fn = 0

nombre_cv_exacts = 0


# 4. Evaluer chaque CV
for annotation in annotations:

    nom_fichier = annotation["fichier"]

    chemin_pdf = DOSSIER_CV / nom_fichier

    contenu_pdf = chemin_pdf.read_bytes()

    # Extraire le texte du PDF
    texte, nombre_pages, pages_ocr, pages_sans_texte = (
        extraire_texte_pdf(contenu_pdf)
    )

    liens_pdf = extraire_liens_pdf(contenu_pdf)

    # Construire le profil candidat
    profil = construire_profil_candidat(
        texte,
        liens_pdf
    )

    # Recuperer les competences attendues
    attendues = set(
        annotation["competences_attendues"]
    )

    # Recuperer les competences extraites
    extraites = set(
        profil["competences"]
    )

    # Calculer les TP, FP et FN
    tp = attendues & extraites

    fp = extraites - attendues

    fn = attendues - extraites

    # Mettre a jour les compteurs
    total_tp += len(tp)
    total_fp += len(fp)
    total_fn += len(fn)

    if attendues == extraites:
        nombre_cv_exacts += 1

    # Afficher les resultats du CV
    print("\n" + "=" * 60)

    print("CV :", nom_fichier)

    print("Attendues :", sorted(attendues))

    print("Extraites :", sorted(extraites))

    print("Vrais positifs :", sorted(tp))

    print("Faux positifs :", sorted(fp))

    print("Faux negatifs :", sorted(fn))

    print("TP :", len(tp))
    print("FP :", len(fp))
    print("FN :", len(fn))


# 5. Calculer la precision globale
precision = (
    total_tp / (total_tp + total_fp)
    if total_tp + total_fp > 0
    else 0.0
)


# 6. Calculer le rappel global
rappel = (
    total_tp / (total_tp + total_fn)
    if total_tp + total_fn > 0
    else 0.0
)


# 7. Calculer le F1-score global
f1 = (
    2 * precision * rappel / (precision + rappel)
    if precision + rappel > 0
    else 0.0
)


# 8. Calculer le taux de correspondance exacte
taux_exact = nombre_cv_exacts / len(annotations)


# 9. Afficher le bilan global
print("\n" + "=" * 60)

print("=== EVALUATION GLOBALE ===")

print("Nombre de CV :", len(annotations))

print("Total TP :", total_tp)
print("Total FP :", total_fp)
print("Total FN :", total_fn)

print(f"\nPrecision : {precision:.4f}")
print(f"Rappel : {rappel:.4f}")
print(f"F1-score : {f1:.4f}")

print(
    f"\nCV parfaitement extraits : "
    f"{nombre_cv_exacts}/{len(annotations)}"
)

print(
    f"Taux de correspondance exacte : "
    f"{taux_exact * 100:.2f} %"
)

print("\nEvaluation terminee !")
