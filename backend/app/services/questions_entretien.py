from backend.app.services.cv_parser import extraire_competences
from backend.app.services.matching import (
    normaliser_competence_matching
)


def calculer_nombre_questions(
    matching: dict,
    nombre_questions: int = 4
) -> int:
    """Adapter le nombre de questions aux competences disponibles."""

    if nombre_questions < 0:
        raise ValueError(
            "Le nombre de questions doit etre positif ou nul."
        )

    competences_autorisees = set(
        matching.get(
            "competences_obligatoires_correspondantes", []
        )
        + matching.get(
            "competences_obligatoires_manquantes", []
        )
        + matching.get(
            "competences_souhaitees_correspondantes", []
        )
        + matching.get(
            "competences_souhaitees_manquantes", []
        )
    )

    return min(
        nombre_questions,
        len(competences_autorisees)
    )


def generer_questions_entretien(
    resultat_matching: dict,
    nombre_questions: int = 4
) -> list[dict]:
    """Generer les questions classiques depuis le matching."""

    questions = []

    competences_traitees = set()

    nombre_effectif = calculer_nombre_questions(
        resultat_matching,
        nombre_questions
    )

    if nombre_effectif == 0:
        return []

    # Respecter la priorite des competences obligatoires

    groupes = [
        (
            "competences_obligatoires_correspondantes",
            "validation"
        ),
        (
            "competences_obligatoires_manquantes",
            "exploration"
        ),
        (
            "competences_souhaitees_correspondantes",
            "validation"
        ),
        (
            "competences_souhaitees_manquantes",
            "exploration"
        )
    ]

    for cle, type_question in groupes:

        competences = resultat_matching.get(cle, [])

        for competence in competences:

            # Eviter les doublons
            if competence in competences_traitees:
                continue

            # Construire la question
            if type_question == "validation":

                texte_question = (
                    f"Vous mentionnez {competence} parmi vos "
                    f"competences. Pouvez-vous donner un exemple "
                    f"concret de son utilisation dans votre parcours "
                    f"et expliquer votre role ?"
                )

            else:

                texte_question = (
                    f"Avez-vous deja utilise {competence} ? "
                    f"Si oui, pouvez-vous decrire dans quel contexte ?"
                )

            questions.append({
                "competence": competence,
                "type": type_question,
                "question": texte_question
            })

            competences_traitees.add(competence)

            # Arreter lorsque le nombre souhaite est atteint
            if len(questions) == nombre_effectif:
                return questions

    return questions


def personnaliser_questions_projets(
    questions: list[dict],
    profil: dict
) -> list[dict]:
    """Personnaliser les questions avec les projets du CV."""

    questions_personnalisees = []

    projets = profil.get("projets", [])

    for question in questions:

        # Copier la question pour conserver l'originale
        nouvelle_question = question.copy()

        # Personnaliser uniquement les questions de validation
        if question["type"] != "validation":
            questions_personnalisees.append(nouvelle_question)
            continue

        competence = normaliser_competence_matching(
            question["competence"]
        )

        # Rechercher un projet utilisant cette competence
        for projet in projets:

            technologies = projet.get("technologies", [])

            technologies_normalisees = {
                normaliser_competence_matching(tech)
                for tech in technologies
            }

            if competence not in technologies_normalisees:
                continue

            nom_projet = (
                projet.get("nom")
                or projet.get("titre")
                or projet.get("intitule")
            )

            if not nom_projet:
                continue

            # Construire une question contextualisee
            nouvelle_question["question"] = (
                f"Vous mentionnez {competence} parmi les "
                f"technologies du projet « {nom_projet} ». "
                f"Pouvez-vous expliquer comment vous l'avez "
                f"utilise et quelle a ete votre contribution ?"
            )

            nouvelle_question["source"] = "projet"
            nouvelle_question["nom_projet"] = nom_projet

            break

        questions_personnalisees.append(nouvelle_question)

    return questions_personnalisees


def personnaliser_questions_experiences(
    questions: list[dict],
    profil: dict
) -> list[dict]:
    """Personnaliser les questions avec les missions du CV."""

    questions_personnalisees = []

    experiences = profil.get("experiences", [])

    for question in questions:

        nouvelle_question = question.copy()

        # Ne personnaliser que les questions de validation
        if nouvelle_question["type"] != "validation":
            questions_personnalisees.append(nouvelle_question)
            continue

        # Conserver une question deja personnalisee
        if nouvelle_question.get("source"):
            questions_personnalisees.append(nouvelle_question)
            continue

        competence = normaliser_competence_matching(
            nouvelle_question["competence"]
        )

        # Parcourir les experiences du candidat
        for experience in experiences:

            entreprise = experience.get("entreprise")
            missions = experience.get("missions", [])

            if not entreprise:
                continue

            # Rechercher la competence dans les missions
            for mission in missions:

                competences_mission = {
                    normaliser_competence_matching(c)
                    for c in extraire_competences(mission)
                }

                if competence not in competences_mission:
                    continue

                # Construire la question personnalisee
                nouvelle_question["question"] = (
                    f"Lors de votre experience chez "
                    f"{entreprise}, vous mentionnez : "
                    f"« {mission} ». "
                    f"Pouvez-vous expliquer votre contribution "
                    f"et comment vous avez utilise "
                    f"{competence} ?"
                )

                nouvelle_question["source"] = "experience"
                nouvelle_question["entreprise"] = entreprise

                break

            # Arreter apres avoir trouve une mission pertinente
            if nouvelle_question.get("source") == "experience":
                break

        questions_personnalisees.append(nouvelle_question)

    return questions_personnalisees
