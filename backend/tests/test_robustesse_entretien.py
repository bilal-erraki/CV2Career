
import json

from unittest.mock import patch

import pymupdf as fitz

from fastapi.testclient import TestClient

from backend.app.main import app


client = TestClient(app)


# 1. Creer un CV PDF fictif

with fitz.open() as document:

    page = document.new_page()

    page.insert_text(
        (50, 50),
        """
Candidat Test

Projets
Projet API - 2026
Python, FastAPI
- Developpement d'une API.

Competences
Python, SQL
""".strip(),
        fontsize=11
    )

    contenu_pdf = document.tobytes()


# 2. Definir les offres

offre_souhaitees = """
Developpeur Python Junior

Nous recherchons un profil junior.

Competences souhaitees
Python, Git, Docker
"""


offre_mixte = """
Developpeur Backend

Nous recherchons un developpeur.

Competences obligatoires
Python, SQL

Competences souhaitees
FastAPI, Git, Docker
"""


offre_nombreuses = """
Developpeur Backend

Nous recherchons un developpeur.

Competences obligatoires
Python, SQL, FastAPI, Git, Docker

Competences souhaitees
PostgreSQL
"""


# 3. Fonction pour appeler l'API

def appeler_api(
    texte_offre,
    mode="gemini"
):

    reponse = client.post(
        "/entretien/pdf",
        files={
            "file": (
                "cv_test.pdf",
                contenu_pdf,
                "application/pdf"
            )
        },
        data={
            "texte_offre": texte_offre,
            "mode_questions": mode
        }
    )

    assert reponse.status_code == 200, reponse.text

    resultat = reponse.json()

    assert resultat["nombre_questions"] == len(
        resultat["questions"]
    )

    return resultat


# 4. Verifier le fallback

def verifier_fallback(resultat, nombre_attendu):

    assert resultat["methode_questions"] == "classique"

    assert resultat["fallback_utilise"] is True

    assert resultat["nombre_questions"] == nombre_attendu

    competences = [
        question["competence"]
        for question in resultat["questions"]
    ]

    assert len(competences) == len(set(competences))

    for question in resultat["questions"]:

        assert question["source"] in (
            "projet",
            "experience",
            "generique"
        )


# 5. Preparer une reponse Gemini valide

questions_valides = [
    {
        "competence": "python",
        "type": "validation",
        "question": (
            "Dans votre Projet API, comment avez-vous "
            "structure votre code Python ?"
        ),
        "source": "projet"
    },
    {
        "competence": "git",
        "type": "exploration",
        "question": (
            "Avez-vous deja utilise Git ? "
            "Si oui, dans quel contexte ?"
        ),
        "source": "generique"
    },
    {
        "competence": "docker",
        "type": "exploration",
        "question": (
            "Avez-vous deja utilise Docker ? "
            "Si oui, pour quel type de projet ?"
        ),
        "source": "generique"
    }
]


CHEMIN_GEMINI = (
    "backend.app.services.questions_llm.interroger_gemini"
)


# TEST 1 : Gemini indisponible

with patch(
    CHEMIN_GEMINI,
    side_effect=RuntimeError("Gemini indisponible")
) as gemini_simule:

    resultat = appeler_api(offre_souhaitees)

    gemini_simule.assert_called_once()

    verifier_fallback(resultat, 3)

print("Test 1 : Gemini indisponible - OK")


# TEST 2 : JSON invalide

with patch(
    CHEMIN_GEMINI,
    return_value="Reponse non JSON"
):

    resultat = appeler_api(offre_souhaitees)

    verifier_fallback(resultat, 3)

print("Test 2 : JSON invalide - OK")


# TEST 3 : Competence non autorisee

questions_incorrectes = [
    question.copy()
    for question in questions_valides
]

questions_incorrectes[2]["competence"] = "java"

with patch(
    CHEMIN_GEMINI,
    return_value=json.dumps({
        "questions": questions_incorrectes
    })
):

    resultat = appeler_api(offre_souhaitees)

    verifier_fallback(resultat, 3)

print("Test 3 : competence non autorisee - OK")


# TEST 4 : Competence dupliquee

questions_dupliquees = [
    question.copy()
    for question in questions_valides
]

questions_dupliquees[2]["competence"] = "git"

with patch(
    CHEMIN_GEMINI,
    return_value=json.dumps({
        "questions": questions_dupliquees
    })
):

    resultat = appeler_api(offre_souhaitees)

    verifier_fallback(resultat, 3)

print("Test 4 : competence dupliquee - OK")


# TEST 5 : Nombre incorrect de questions

with patch(
    CHEMIN_GEMINI,
    return_value=json.dumps({
        "questions": questions_valides[:2]
    })
):

    resultat = appeler_api(offre_souhaitees)

    verifier_fallback(resultat, 3)

print("Test 5 : nombre incorrect de questions - OK")


# TEST 6 : Offre avec uniquement des souhaitées

with patch(
    CHEMIN_GEMINI,
    side_effect=ValueError("Erreur simulee")
):

    resultat = appeler_api(offre_souhaitees)

    verifier_fallback(resultat, 3)

    competences = {
        question["competence"]
        for question in resultat["questions"]
    }

    assert competences == {
        "python", "git", "docker"
    }

    types = {
        question["competence"]: question["type"]
        for question in resultat["questions"]
    }

    assert types["python"] == "validation"
    assert types["git"] == "exploration"
    assert types["docker"] == "exploration"

print("Test 6 : uniquement competences souhaitees - OK")


# TEST 7 : Gemini valide avec trois questions

with patch(
    CHEMIN_GEMINI,
    return_value=json.dumps({
        "questions": questions_valides
    })
) as gemini_simule:

    resultat = appeler_api(offre_souhaitees)

    gemini_simule.assert_called_once()

    assert resultat["methode_questions"] == "gemini"

    assert resultat["fallback_utilise"] is False

    assert resultat["nombre_questions"] == 3

    # Verifier que le prompt demande bien trois questions
    prompt_envoye = gemini_simule.call_args.args[0]

    assert "3 questions d'entretien pertinentes" in (
        prompt_envoye
    )

    # Verifier que les questions Gemini ne sont pas reecrites
    assert resultat["questions"] == questions_valides

print("Test 7 : Gemini valide et questions conservees - OK")


# TEST 8 : Mode classique explicite

with patch(CHEMIN_GEMINI) as gemini_simule:

    resultat = appeler_api(
        offre_souhaitees,
        mode="classique"
    )

    gemini_simule.assert_not_called()

    assert resultat["methode_questions"] == "classique"

    assert resultat["fallback_utilise"] is False

    assert resultat["nombre_questions"] == 3

print("Test 8 : mode classique - OK")


# TEST 9 : Obligatoires puis souhaitees

with patch(
    CHEMIN_GEMINI,
    side_effect=ValueError("Erreur simulee")
):

    resultat = appeler_api(offre_mixte)

    verifier_fallback(resultat, 4)

    competences = [
        question["competence"]
        for question in resultat["questions"]
    ]

    assert set(competences[:2]) == {
        "python", "sql"
    }

    assert set(competences[2:]).issubset({
        "fastapi", "git", "docker"
    })

print("Test 9 : priorite aux obligatoires - OK")


# TEST 10 : Plus de quatre obligatoires

with patch(
    CHEMIN_GEMINI,
    side_effect=ValueError("Erreur simulee")
):

    resultat = appeler_api(offre_nombreuses)

    verifier_fallback(resultat, 4)

    competences = {
        question["competence"]
        for question in resultat["questions"]
    }

    assert competences.issubset({
        "python", "sql", "fastapi", "git", "docker"
    })

    assert "postgresql" not in competences

print("Test 10 : limitation a quatre questions - OK")


print("\n=== BILAN ===")

print("Tests reussis : 10/10")

print("Aucun appel reel a Gemini.")

print("\nTous les tests de robustesse sont reussis !")
