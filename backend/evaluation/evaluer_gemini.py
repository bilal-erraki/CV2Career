
import json
import time

from pathlib import Path

from backend.app.services.questions_entretien import (
    calculer_nombre_questions
)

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

from backend.app.services.questions_llm import (
    generer_questions_llm
)


# 1. Definir les chemins

RACINE = Path(__file__).resolve().parents[2]

DOSSIER = RACINE / "data" / "evaluation"

DOSSIER_CV = DOSSIER / "test_independant" / "cv"

DOSSIER_OFFRES = DOSSIER / "offres"

DOSSIER_RESULTATS = DOSSIER / "questions_gemini"

DOSSIER_RESULTATS.mkdir(
    parents=True,
    exist_ok=True
)

NOMBRE_QUESTIONS = 4


# 2. Creer une offre ciblee pour la personnalisation

offre_personnalisation = """
Ingenieur Intelligence Artificielle

Nous recherchons un ingenieur IA pour developper
et deployer des applications intelligentes.

Compétences obligatoires
Deep Learning, PyTorch, SQL

Compétences souhaitées
FastAPI
"""


# 3. Definir les scenarios

scenarios = [
    {
        "id": "S01",
        "nom": "Validation et exploration",
        "cv": "cv_06_data_scientist.pdf",
        "offre": "offre_01.txt"
    },
    {
        "id": "S02",
        "nom": "Personnalisation",
        "cv": "cv_08_ingenieur_ia.pdf",
        "texte_offre": offre_personnalisation
    },
    {
        "id": "S03",
        "nom": "Correspondance totale",
        "cv": "cv_09_data_analyst.pdf",
        "offre": "offre_03.txt"
    },
    {
        "id": "S04",
        "nom": "Aucune competence declaree",
        "cv": "cv_07_python.pdf",
        "offre": "offre_02.txt"
    },
    {
        "id": "S05",
        "nom": "Nombre insuffisant de competences",
        "cv": "cv_06_data_scientist.pdf",
        "offre": "offre_05.txt"
    }
]


# 4. Analyser un CV

def analyser_cv(nom_fichier):

    contenu = (
        DOSSIER_CV / nom_fichier
    ).read_bytes()

    texte, _, _, _ = extraire_texte_pdf(contenu)

    liens = extraire_liens_pdf(contenu)

    return construire_profil_candidat(
        texte,
        liens
    )


# 5. Charger une offre

def analyser_offre(scenario):

    if "texte_offre" in scenario:

        texte = scenario["texte_offre"]

    else:

        texte = (
            DOSSIER_OFFRES / scenario["offre"]
        ).read_text(encoding="utf-8")

    return construire_offre_depuis_texte(texte)


# 6. Initialiser les compteurs

resultats = []

nombre_appels = 0
nombre_succes = 0
nombre_echecs = 0
nombre_impossibles = 0

temps_generation = []

total_questions = 0

types_questions = {
    "validation": 0,
    "exploration": 0
}

sources_questions = {
    "projet": 0,
    "experience": 0,
    "generique": 0
}


# 7. Evaluer chaque scenario

for scenario in scenarios:

    print("\n" + "=" * 70)

    print("Scenario :", scenario["id"])
    print("Nom :", scenario["nom"])

    profil = analyser_cv(scenario["cv"])

    offre = analyser_offre(scenario)

    matching = comparer_candidat_offre(
        profil["competences"],
        offre
    )

    obligatoires = set(
        matching["competences_obligatoires_correspondantes"]
        + matching["competences_obligatoires_manquantes"]
    )

    souhaitees = set(
        matching["competences_souhaitees_correspondantes"]
        + matching["competences_souhaitees_manquantes"]
    )

    autorisees = obligatoires | souhaitees

    nombre_effectif = calculer_nombre_questions(
    matching,
    NOMBRE_QUESTIONS
    )

    resultat = {
        "scenario": scenario,
        "profil": profil,
        "offre": offre.model_dump(),
        "matching": matching,
        "nombre_demande": NOMBRE_QUESTIONS
    }

    resultat["nombre_effectif"] = nombre_effectif
    resultat["version_prompt"] = "V2"

    print("Nombre de questions demande :", NOMBRE_QUESTIONS)
    print("Nombre de questions attendu :", nombre_effectif)

    print("Titre offre :", offre.titre)

    print(
        "Competences candidat :",
        profil["competences"]
    )

    print("Obligatoires :", sorted(obligatoires))
    print("Souhaitees :", sorted(souhaitees))

    print(
        "Nombre de competences autorisees :",
        len(autorisees)
    )


    # 8. Verifier les competences disponibles

    if nombre_effectif == 0:

        nombre_impossibles += 1

        resultat["statut"] = "impossible"

        resultat["erreur"] = (
            "Aucune competence disponible "
            "pour generer des questions."
        )

        resultat["questions"] = []

        resultats.append(resultat)

        print("STATUT : IMPOSSIBLE")

        print(resultat["erreur"])

        print("Aucun appel Gemini effectue.")

        continue


    # 9. Appeler Gemini

    nombre_appels += 1

    debut = time.perf_counter()

    try:

        questions = generer_questions_llm(
            profil,
            offre,
            matching,
            nombre_questions=NOMBRE_QUESTIONS
        )

        if len(questions) != nombre_effectif:

            raise ValueError(
                f"Nombre de questions incorrect : "
                f"{len(questions)} au lieu de "
                f"{nombre_effectif}."
            )

        duree = time.perf_counter() - debut

        nombre_succes += 1

        temps_generation.append(duree)

        resultat["statut"] = "succes"

        resultat["duree"] = duree

        resultat["questions"] = questions

        total_questions += len(questions)

        print("\nSTATUT : SUCCES")

        print("Nombre de questions :", len(questions))

        print(f"Temps de generation : {duree:.4f} s")


        # 10. Afficher les questions generees

        for i, question in enumerate(questions, 1):

            types_questions[question["type"]] += 1

            sources_questions[question["source"]] += 1

            print(f"\nQuestion {i}")

            print(
                "Competence :",
                question["competence"]
            )

            print("Type :", question["type"])

            print("Source :", question["source"])

            print("Question :", question["question"])


    except Exception as erreur:

        duree = time.perf_counter() - debut

        nombre_echecs += 1

        resultat["statut"] = "echec"

        resultat["duree"] = duree

        resultat["questions"] = []

        resultat["type_erreur"] = type(erreur).__name__

        resultat["erreur"] = str(erreur)

        print("\nSTATUT : ECHEC")

        print(
            "Type erreur :",
            type(erreur).__name__
        )

        print("Erreur :", str(erreur))

        print(f"Temps avant echec : {duree:.4f} s")


    resultats.append(resultat)


# 11. Calculer les performances globales

taux_succes = (
    nombre_succes / nombre_appels
    if nombre_appels
    else 0.0
)

temps_moyen = (
    sum(temps_generation) / len(temps_generation)
    if temps_generation
    else None
)


# 12. Afficher le bilan

print("\n" + "=" * 70)

print("=== EVALUATION AUTOMATIQUE GEMINI ===")

print("Nombre de scenarios :", len(scenarios))

print("Appels de generation :", nombre_appels)

print("Scenarios reussis :", nombre_succes)

print("Scenarios echoues :", nombre_echecs)

print("Scenarios impossibles :", nombre_impossibles)

print(f"Taux de succes : {taux_succes:.2%}")

print("Nombre total de questions :", total_questions)


print("\n--- TYPES DES QUESTIONS ---")

for type_question, nombre in types_questions.items():

    print(type_question, ":", nombre)


print("\n--- SOURCES DES QUESTIONS ---")

for source, nombre in sources_questions.items():

    print(source, ":", nombre)


print("\n--- TEMPS DE GENERATION ---")

if temps_moyen is not None:

    print(f"Temps moyen : {temps_moyen:.4f} s")

    print(f"Temps minimum : {min(temps_generation):.4f} s")

    print(f"Temps maximum : {max(temps_generation):.4f} s")

else:

    print("Aucune generation reussie.")


# 13. Enregistrer les resultats

chemin_resultats = (
    DOSSIER_RESULTATS / "resultats_gemini_v2.json"
)

with chemin_resultats.open(
    "w",
    encoding="utf-8"
) as fichier:

    json.dump(
        resultats,
        fichier,
        ensure_ascii=False,
        indent=4
    )

print("\nResultats enregistres dans :")

print(chemin_resultats)

print("\nEvaluation terminee !")
