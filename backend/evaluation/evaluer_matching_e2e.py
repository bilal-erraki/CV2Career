
import json
import math

from pathlib import Path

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


# 1. Definir les chemins

RACINE = Path(__file__).resolve().parents[2]

DOSSIER = RACINE / "data" / "evaluation"


# 2. Charger les annotations

def charger_annotations(chemin):

    with chemin.open("r", encoding="utf-8") as fichier:
        return json.load(fichier)


annotations_dev = charger_annotations(
    DOSSIER / "annotations.json"
)

annotations_test = charger_annotations(
    DOSSIER / "test_independant" / "annotations.json"
)

annotations_offres = charger_annotations(
    DOSSIER / "offres" / "annotations.json"
)


# 3. Definir les datasets

datasets = [
    {
        "nom": "Developpement numerique",
        "dossier": DOSSIER / "cv",
        "annotations": annotations_dev
    },
    {
        "nom": "Test independant",
        "dossier": (
            DOSSIER / "test_independant" / "cv"
        ),
        "annotations": annotations_test
    },
    {
        "nom": "CV scannes",
        "dossier": DOSSIER / "cv_scannes",
        "annotations": annotations_dev
    }
]


# 4. Analyser les offres reelles

offres = []

for annotation in annotations_offres:

    if not annotation["offre_valide"]:
        continue

    chemin = (
        DOSSIER / "offres" / annotation["fichier"]
    )

    texte = chemin.read_text(encoding="utf-8")

    offre = construire_offre_depuis_texte(texte)

    offres.append({
        "annotation": annotation,
        "offre": offre
    })


# 5. Analyser un CV PDF

def analyser_cv(chemin):

    contenu = chemin.read_bytes()

    texte, _, pages_ocr, _ = extraire_texte_pdf(
        contenu
    )

    liens = extraire_liens_pdf(contenu)

    profil = construire_profil_candidat(
        texte,
        liens
    )

    return profil, pages_ocr


# 6. Calculer le matching de reference

def calculer_reference(
    competences_candidat,
    annotation_offre
):

    reference = {}

    for categorie, suffixe in [
        ("obligatoires", "obligatoire"),
        ("souhaitees", "souhaite")
    ]:

        exigences = set(
            annotation_offre[
                f"competences_{categorie}"
            ]
        )

        competences = set(competences_candidat)

        correspondantes = competences & exigences

        manquantes = exigences - competences

        score = (
            len(correspondantes) / len(exigences) * 100
            if exigences
            else None
        )

        reference[f"score_{suffixe}"] = score

        reference[
            f"competences_{categorie}_correspondantes"
        ] = sorted(correspondantes)

        reference[
            f"competences_{categorie}_manquantes"
        ] = sorted(manquantes)

    return reference


# 7. Comparer les scores

def scores_identiques(attendu, predit):

    if attendu is None or predit is None:

        return attendu is None and predit is None

    return math.isclose(
        attendu,
        predit,
        rel_tol=0,
        abs_tol=0.0051
    )


# 8. Evaluer un dataset

def evaluer_dataset(dataset):

    nombre_matching = 0
    matching_exacts = 0
    nombre_cv_ocr = 0

    compteurs = {}

    erreurs_scores = {
        "score_obligatoire": [],
        "score_souhaite": []
    }

    erreurs_non_applicables = 0

    print("\n" + "=" * 70)

    print("DATASET :", dataset["nom"])

    for annotation_cv in dataset["annotations"]:

        chemin = (
            dataset["dossier"]
            / annotation_cv["fichier"]
        )

        profil, pages_ocr = analyser_cv(chemin)

        if pages_ocr:
            nombre_cv_ocr += 1

        # Les deux datasets utilisent des cles
        # d'annotations differentes

        if "competences_attendues" in annotation_cv:

            competences_attendues = annotation_cv[
                "competences_attendues"
            ]

        else:

            competences_attendues = annotation_cv[
                "competences"
            ]

        competences_extraites = profil["competences"]

        print("\nCV :", annotation_cv["fichier"])

        print("Pages OCR :", pages_ocr)

        print(
            "Competences attendues :",
            competences_attendues
        )

        print(
            "Competences extraites :",
            competences_extraites
        )

        cv_exacts = 0

        # Comparer le candidat a toutes les offres

        for element in offres:

            nombre_matching += 1

            annotation_offre = element["annotation"]

            # Resultat obtenu avec les extracteurs

            prediction = comparer_candidat_offre(
                competences_extraites,
                element["offre"]
            )

            # Resultat attendu selon les annotations

            reference = calculer_reference(
                competences_attendues,
                annotation_offre
            )

            matching_correct = True

            for champ, attendu in reference.items():

                predit = prediction[champ]

                if champ.startswith("score"):

                    correct = scores_identiques(
                        attendu,
                        predit
                    )

                    if (
                        attendu is not None
                        and predit is not None
                    ):

                        erreurs_scores[champ].append(
                            abs(attendu - predit)
                        )

                    elif not correct:

                        erreurs_non_applicables += 1

                else:

                    correct = (
                        sorted(attendu) == sorted(predit)
                    )

                if champ not in compteurs:
                    compteurs[champ] = 0

                if correct:

                    compteurs[champ] += 1

                else:

                    matching_correct = False

                    print(
                        "\nERREUR - Offre :",
                        annotation_offre["fichier"]
                    )

                    print("Champ :", champ)
                    print("Attendu :", attendu)
                    print("Predit :", predit)

            if matching_correct:

                matching_exacts += 1
                cv_exacts += 1

        print(
            f"Matching corrects : "
            f"{cv_exacts}/{len(offres)}"
        )

    # 9. Afficher les resultats du dataset

    print("\n--- BILAN DU DATASET ---")

    print("Dataset :", dataset["nom"])

    print(
        "Nombre de CV :",
        len(dataset["annotations"])
    )

    print("CV avec OCR :", nombre_cv_ocr)

    print("Nombre de matching :", nombre_matching)

    for champ, corrects in compteurs.items():

        print(
            f"{champ} : "
            f"{corrects}/{nombre_matching} "
            f"({corrects / nombre_matching:.2%})"
        )

    print("\n--- ERREURS NUMERIQUES ---")

    for champ, erreurs in erreurs_scores.items():

        if erreurs:

            mae = sum(erreurs) / len(erreurs)

            print("\nChamp :", champ)

            print("Scores compares :", len(erreurs))

            print(f"MAE : {mae:.6f}")

            print(
                f"Erreur maximale : "
                f"{max(erreurs):.6f}"
            )

    print(
        "\nErreurs de scores non applicables :",
        erreurs_non_applicables
    )

    print(
        f"Matching exacts : "
        f"{matching_exacts}/{nombre_matching}"
    )

    print(
        f"Taux de correspondance exacte : "
        f"{matching_exacts / nombre_matching:.2%}"
    )

    return {
        "nom": dataset["nom"],
        "total": nombre_matching,
        "exacts": matching_exacts
    }


# 10. Evaluer les trois datasets

resultats = []

for dataset in datasets:

    resultat = evaluer_dataset(dataset)

    resultats.append(resultat)


# 11. Afficher le bilan global

print("\n" + "=" * 70)

print("=== EVALUATION GLOBALE MATCHING E2E ===")

for resultat in resultats:

    total = resultat["total"]

    exacts = resultat["exacts"]

    print(
        f"{resultat['nom']} : "
        f"{exacts}/{total} "
        f"({exacts / total:.2%})"
    )

total_matching = sum(
    resultat["total"]
    for resultat in resultats
)

total_exacts = sum(
    resultat["exacts"]
    for resultat in resultats
)

print("\nNombre total de matching :", total_matching)

print("Matching exacts :", total_exacts)

print(
    f"Correspondance globale : "
    f"{total_exacts / total_matching:.2%}"
)

print("\nEvaluation terminee !")
