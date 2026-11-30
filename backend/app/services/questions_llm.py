
from typing import Literal

from pydantic import BaseModel, Field, ValidationError

from backend.app.schemas import OffreEmploi

from backend.app.services.prompt_entretien import (
    construire_prompt_entretien
)

from backend.app.services.gemini_client import (
    interroger_gemini
)

from backend.app.services.questions_entretien import (
    calculer_nombre_questions
)

# 1. Définir la structure d'une question
class QuestionLLM(BaseModel):
    competence: str = Field(min_length=1)

    type: Literal["validation", "exploration"]

    question: str = Field(min_length=1)

    source: Literal[
        "projet",
        "experience",
        "generique"
    ]


# 2. Définir la structure de la réponse
class ReponseQuestionsLLM(BaseModel):
    questions: list[QuestionLLM]


# 3. Générer les questions avec Gemini
def generer_questions_llm(
    profil: dict,
    offre: OffreEmploi,
    matching: dict,
    nombre_questions: int = 4
) -> list[dict]:

    # Adapter le nombre de questions
    nombre_questions = calculer_nombre_questions(
        matching,
        nombre_questions
    )

    # Eviter un appel inutile a Gemini
    if nombre_questions == 0:
        return []

    # Construire le prompt
    prompt = construire_prompt_entretien(
        profil,
        offre,
        matching,
        nombre_questions
    )

    # Envoyer le prompt à Gemini
    reponse = interroger_gemini(prompt)

    # Supprimer un éventuel bloc Markdown
    texte = reponse.strip()

    if texte.startswith("```"):
        lignes = texte.splitlines()

        if lignes[-1].strip() == "```":
            texte = "\n".join(lignes[1:-1])

    # Valider le JSON avec Pydantic
    try:
        resultat = ReponseQuestionsLLM.model_validate_json(
            texte
        )

    except ValidationError as erreur:
        raise ValueError(
            "La réponse de Gemini n'est pas "
            "un JSON conforme au format attendu."
        ) from erreur

    # Vérifier le nombre de questions
    if len(resultat.questions) != nombre_questions:
        raise ValueError(
            f"Gemini a généré {len(resultat.questions)} "
            f"questions au lieu de {nombre_questions}."
        )
    
    # Convertir les questions en dictionnaires
    questions = [
        question.model_dump()
        for question in resultat.questions
    ]

    # Recuperer les competences declarees
    competences_connues = set(
        matching.get(
            "competences_obligatoires_correspondantes", []
        )
        + matching.get(
            "competences_souhaitees_correspondantes", []
        )
    )

    # Recuperer les competences non declarees
    competences_manquantes = set(
        matching.get(
            "competences_obligatoires_manquantes", []
        )
        + matching.get(
            "competences_souhaitees_manquantes", []
        )
    )

    # Determiner automatiquement le type des questions
    for question in questions:

        competence = question["competence"]

        if competence in competences_connues:
            question["type"] = "validation"

        elif competence in competences_manquantes:
            question["type"] = "exploration"

    # Verifier les regles metier
    verifier_questions_llm(
        questions,
        matching,
        nombre_questions
    )

    return questions



def verifier_questions_llm(
    questions: list[dict],
    matching: dict,
    nombre_questions: int
) -> None:
    """Vérifier les règles métier des questions Gemini."""

    # 1. Récupérer les compétences du matching
    obligatoires_connues = set(
        matching.get(
            "competences_obligatoires_correspondantes", []
        )
    )

    obligatoires_manquantes = set(
        matching.get(
            "competences_obligatoires_manquantes", []
        )
    )

    souhaitees_connues = set(
        matching.get(
            "competences_souhaitees_correspondantes", []
        )
    )

    souhaitees_manquantes = set(
        matching.get(
            "competences_souhaitees_manquantes", []
        )
    )

    obligatoires = (
        obligatoires_connues | obligatoires_manquantes
    )

    connues = obligatoires_connues | souhaitees_connues
    manquantes = (
        obligatoires_manquantes | souhaitees_manquantes
    )

    competences_autorisees = connues | manquantes

    # 2. Vérifier le nombre de questions
    if len(questions) != nombre_questions:
        raise ValueError(
            "Nombre de questions incorrect."
        )

    competences_generees = [
        question["competence"]
        for question in questions
    ]

    # 3. Vérifier les doublons
    if len(set(competences_generees)) != len(
        competences_generees
    ):
        raise ValueError(
            "Gemini a généré plusieurs questions "
            "pour la même compétence."
        )

    # 4. Vérifier les compétences autorisées
    for question in questions:
        competence = question["competence"]

        if competence not in competences_autorisees:
            raise ValueError(
                f"Compétence non autorisée : {competence}"
            )

        # Compétence déclarée : validation
        if competence in connues:
            if question["type"] != "validation":
                raise ValueError(
                    f"Type incorrect pour {competence}"
                )

        # Compétence non déclarée : exploration
        if competence in manquantes:
            if question["type"] != "exploration":
                raise ValueError(
                    f"Type incorrect pour {competence}"
                )

            if question["source"] != "generique":
                raise ValueError(
                    f"Source incorrecte pour {competence}"
                )

    # 5. Vérifier la priorité des compétences obligatoires
    if len(obligatoires) <= nombre_questions:

        competences_oubliees = (
            obligatoires - set(competences_generees)
        )

        if competences_oubliees:
            raise ValueError(
                "Compétences obligatoires oubliées : "
                + ", ".join(sorted(competences_oubliees))
            )

    else:
        # Si toutes les compétences obligatoires ne peuvent
        # pas être couvertes, ne pas utiliser les souhaitées.
        if not set(competences_generees).issubset(
            obligatoires
        ):
            raise ValueError(
                "Les compétences obligatoires "
                "doivent être prioritaires."
            )
