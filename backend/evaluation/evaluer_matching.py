
import json
import math

from pathlib import Path

from backend.app.schemas import OffreEmploi

from backend.app.services.matching import (
    comparer_candidat_offre
)


# 1. Definir les chemins

RACINE = Path(__file__).resolve().parents[2]

DOSSIER_EVALUATION = RACINE / "data" / "evaluation"

CHEMIN_CV = (
    DOSSIER_EVALUATION
    / "test_independant"
    / "annotations.json"
)

CHEMIN_OFFRES = (
    DOSSIER_EVALUATION
    / "offres"
    / "annotations.json"
)


# 2. Charger les annotations

with CHEMIN_CV.open("r", encoding="utf-8") as fichier:

    candidats = json.load(fichier)


with CHEMIN_OFFRES.open("r", encoding="utf-8") as fichier:

    offres = json.load(fichier)


# Conserver uniquement les offres valides

offres = [
    offre
    for offre in offres
    if offre["offre_valide"]
]


# 3. Calculer les resultats attendus

def calculer_reference(competences, exigences):

    correspondantes = []
    manquantes = []

    for competence in exigences:

        if competence in competences:

            correspondantes.append(competence)

        else:

            manquantes.append(competence)

    score = (
        len(correspondantes) / len(exigences) * 100
        if exigences
        else None
    )

    return score, correspondantes, manquantes


# 4. Comparer les scores

def scores_identiques(attendu, predit):

    if attendu is None or predit is None:

        return attendu is None and predit is None

    return math.isclose(
        attendu,
        predit,
        rel_tol=0,
        abs_tol=0.0051
    )


# 5. Initialiser les compteurs

champs = [
    "score_obligatoire",
    "score_souhaite",
    "competences_obligatoires_correspondantes",
    "competences_obligatoires_manquantes",
    "competences_souhaitees_correspondantes",
    "competences_souhaitees_manquantes"
]

compteurs = {
    champ: 0
    for champ in champs
}

nombre_matching = 0

matching_exacts = 0

erreurs_scores = {
    "score_obligatoire": [],
    "score_souhaite": []
}


# 6. Comparer chaque candidat a chaque offre

for candidat in candidats:

    competences = candidat["competences"]

    for annotation in offres:

        nombre_matching += 1

        # Construire l'offre depuis les annotations

        offre = OffreEmploi(
            titre=annotation["fichier"],
            description="Offre fictive pour evaluation.",
            competences_obligatoires=(
                annotation["competences_obligatoires"]
            ),
            competences_souhaitees=(
                annotation["competences_souhaitees"]
            )
        )

        # Calculer le matching avec notre moteur

        prediction = comparer_candidat_offre(
            competences,
            offre
        )

        # Calculer les references obligatoires

        score_ob, corr_ob, manq_ob = calculer_reference(
            competences,
            annotation["competences_obligatoires"]
        )

        # Calculer les references souhaitees

        score_so, corr_so, manq_so = calculer_reference(
            competences,
            annotation["competences_souhaitees"]
        )

        reference = {
            "score_obligatoire": score_ob,
            "score_souhaite": score_so,

            "competences_obligatoires_correspondantes":
                corr_ob,

            "competences_obligatoires_manquantes":
                manq_ob,

            "competences_souhaitees_correspondantes":
                corr_so,

            "competences_souhaitees_manquantes":
                manq_so
        }

        # Comparer tous les champs

        matching_correct = True

        print("\n" + "=" * 60)

        print("CV :", candidat["fichier"])

        print("Offre :", annotation["fichier"])

        print("Competences candidat :", competences)

        for champ in champs:

            attendu = reference[champ]

            predit = prediction[champ]

            # Comparer les scores numeriques

            if champ.startswith("score"):

                correct = scores_identiques(
                    attendu,
                    predit
                )

                if attendu is not None and predit is not None:

                    erreurs_scores[champ].append(
                        abs(attendu - predit)
                    )

                print(
                    champ,
                    "| Attendu :", attendu,
                    "| Predit :", predit
                )

            # Comparer les listes de competences

            else:

                correct = (
                    sorted(attendu) == sorted(predit)
                )

            # Mettre a jour les compteurs

            if correct:

                compteurs[champ] += 1

            else:

                matching_correct = False

                print("\nERREUR :", champ)

                print("Attendu :", attendu)

                print("Predit :", predit)

        # Verifier le matching complet

        if matching_correct:

            matching_exacts += 1

        print(
            "Resultat :",
            "OK" if matching_correct else "ERREUR"
        )


# 7. Afficher les resultats globaux

print("\n" + "=" * 60)

print("=== EVALUATION GLOBALE DU MATCHING ===")

print("Nombre de candidats :", len(candidats))

print("Nombre d'offres :", len(offres))

print("Nombre de matching :", nombre_matching)


# 8. Afficher les performances par champ

for champ, corrects in compteurs.items():

    taux = corrects / nombre_matching

    print("\nChamp :", champ)

    print(
        f"Resultats corrects : "
        f"{corrects}/{nombre_matching}"
    )

    print(f"Exactitude : {taux:.2%}")


# 9. Calculer les erreurs moyennes des scores

print("\n--- ERREURS DES SCORES ---")

for champ, erreurs in erreurs_scores.items():

    if erreurs:

        mae = sum(erreurs) / len(erreurs)

        print("\nChamp :", champ)

        print("Scores numeriques compares :", len(erreurs))

        print(f"MAE : {mae:.6f}")

        print(f"Erreur maximale : {max(erreurs):.6f}")


# 10. Afficher la correspondance globale

print("\n--- BILAN GLOBAL ---")

print(
    f"Matching parfaitement calcules : "
    f"{matching_exacts}/{nombre_matching}"
)

print(
    f"Taux de correspondance exacte : "
    f"{matching_exacts / nombre_matching:.2%}"
)

print("\nEvaluation terminee !")
