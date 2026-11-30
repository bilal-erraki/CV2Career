
import json

from pathlib import Path

from backend.app.services.offre_parser import (
    construire_offre_depuis_texte
)


# 1. Definir les chemins

RACINE = Path(__file__).resolve().parents[2]

DOSSIER_OFFRES = (
    RACINE / "data" / "evaluation" / "offres"
)


# 2. Charger les annotations de reference

with (DOSSIER_OFFRES / "annotations.json").open(
    "r",
    encoding="utf-8"
) as fichier:

    annotations = json.load(fichier)


# 3. Comparer les competences

def comparer_competences(attendues, extraites):

    attendues = {
        competence.strip().casefold()
        for competence in attendues
    }

    extraites = {
        competence.strip().casefold()
        for competence in extraites
    }

    tp = attendues & extraites

    fp = extraites - attendues

    fn = attendues - extraites

    return tp, fp, fn


# 4. Calculer les metriques

def calculer_metriques(tp, fp, fn):

    precision = (
        tp / (tp + fp)
        if tp + fp
        else 0.0
    )

    rappel = (
        tp / (tp + fn)
        if tp + fn
        else 0.0
    )

    f1 = (
        2 * precision * rappel / (precision + rappel)
        if precision + rappel
        else 0.0
    )

    return precision, rappel, f1


# 5. Initialiser les compteurs

categories = [
    "competences_obligatoires",
    "competences_souhaitees"
]

compteurs = {
    categorie: {
        "tp": 0,
        "fp": 0,
        "fn": 0,
        "offres_exactes": 0
    }
    for categorie in categories
}

nombre_validations_correctes = 0

nombre_offres_exactes = 0

offres_valides_acceptees = 0
offres_valides_rejetees = 0

offres_invalides_acceptees = 0
offres_invalides_rejetees = 0


# 6. Evaluer chaque offre

for annotation in annotations:

    nom_fichier = annotation["fichier"]

    chemin_offre = DOSSIER_OFFRES / nom_fichier

    texte = chemin_offre.read_text(
        encoding="utf-8"
    )

    valide_attendue = annotation["offre_valide"]

    print("\n" + "=" * 60)

    print("Offre :", nom_fichier)

    # Analyser l'offre

    try:

        offre = construire_offre_depuis_texte(texte)

        valide_predite = True

        predictions = {
            "competences_obligatoires":
                offre.competences_obligatoires,

            "competences_souhaitees":
                offre.competences_souhaitees
        }

        print("Titre extrait :", offre.titre)

    except ValueError as erreur:

        valide_predite = False

        predictions = {
            "competences_obligatoires": [],
            "competences_souhaitees": []
        }

        print("Offre rejetee :", str(erreur))


    # 7. Evaluer la validation de l'offre

    validation_correcte = (
        valide_attendue == valide_predite
    )

    if validation_correcte:

        nombre_validations_correctes += 1

    if valide_attendue and valide_predite:

        offres_valides_acceptees += 1

    elif valide_attendue and not valide_predite:

        offres_valides_rejetees += 1

    elif not valide_attendue and valide_predite:

        offres_invalides_acceptees += 1

    else:

        offres_invalides_rejetees += 1


    print("Validite attendue :", valide_attendue)

    print("Validite predite :", valide_predite)

    print("Validation correcte :", validation_correcte)


    offre_exacte = validation_correcte


    # 8. Evaluer les deux categories de competences

    for categorie in categories:

        attendues = annotation[categorie]

        extraites = predictions[categorie]

        tp, fp, fn = comparer_competences(
            attendues,
            extraites
        )

        compteurs[categorie]["tp"] += len(tp)

        compteurs[categorie]["fp"] += len(fp)

        compteurs[categorie]["fn"] += len(fn)

        if not fp and not fn:

            compteurs[categorie]["offres_exactes"] += 1

        else:

            offre_exacte = False

        print(f"\n--- {categorie.upper()} ---")

        print("Attendues :", sorted(attendues))

        print("Extraites :", sorted(extraites))

        print("Faux positifs :", sorted(fp))

        print("Faux negatifs :", sorted(fn))

        print(
            "TP :", len(tp),
            "| FP :", len(fp),
            "| FN :", len(fn)
        )


    # 9. Verifier la correspondance globale

    if offre_exacte:

        nombre_offres_exactes += 1

    print("\nOffre entierement correcte :", offre_exacte)


# 10. Afficher les resultats globaux

nombre_offres = len(annotations)

print("\n" + "=" * 60)

print("=== EVALUATION GLOBALE DES OFFRES ===")

print("Nombre d'offres :", nombre_offres)


for categorie, valeurs in compteurs.items():

    precision, rappel, f1 = calculer_metriques(
        valeurs["tp"],
        valeurs["fp"],
        valeurs["fn"]
    )

    print(f"\n--- {categorie.upper()} ---")

    print("Total TP :", valeurs["tp"])

    print("Total FP :", valeurs["fp"])

    print("Total FN :", valeurs["fn"])

    print(f"Precision : {precision:.4f}")

    print(f"Rappel : {rappel:.4f}")

    print(f"F1-score : {f1:.4f}")

    print(
        f"Offres parfaitement extraites : "
        f"{valeurs['offres_exactes']}/{nombre_offres}"
    )


# 11. Calculer les metriques combinees

total_tp = sum(
    valeurs["tp"]
    for valeurs in compteurs.values()
)

total_fp = sum(
    valeurs["fp"]
    for valeurs in compteurs.values()
)

total_fn = sum(
    valeurs["fn"]
    for valeurs in compteurs.values()
)

precision, rappel, f1 = calculer_metriques(
    total_tp,
    total_fp,
    total_fn
)

print("\n--- EXTRACTION GLOBALE DES COMPETENCES ---")

print("Total TP :", total_tp)

print("Total FP :", total_fp)

print("Total FN :", total_fn)

print(f"Precision : {precision:.4f}")

print(f"Rappel : {rappel:.4f}")

print(f"F1-score : {f1:.4f}")


# 12. Afficher les resultats de validation

print("\n--- VALIDATION DES OFFRES ---")

print(
    "Offres valides acceptees :",
    offres_valides_acceptees
)

print(
    "Offres valides rejetees :",
    offres_valides_rejetees
)

print(
    "Offres invalides acceptees :",
    offres_invalides_acceptees
)

print(
    "Offres invalides rejetees :",
    offres_invalides_rejetees
)

print(
    f"Validations correctes : "
    f"{nombre_validations_correctes}/{nombre_offres}"
)

print(
    f"Taux de validation correcte : "
    f"{nombre_validations_correctes / nombre_offres * 100:.2f} %"
)


# 13. Afficher le bilan final

print("\n--- CORRESPONDANCE GLOBALE ---")

print(
    f"Offres entierement correctes : "
    f"{nombre_offres_exactes}/{nombre_offres}"
)

print(
    f"Taux de correspondance exacte : "
    f"{nombre_offres_exactes / nombre_offres * 100:.2f} %"
)

print("\nEvaluation terminee !")
