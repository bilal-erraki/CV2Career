
from pathlib import Path
from backend.app.services.sections_parser import extraire_sections
from backend.app.schemas import OffreEmploi
from backend.app.services.matching import comparer_candidat_offre

from backend.app.services.questions_entretien import (
    generer_questions_entretien,
    personnaliser_questions_projets,
    personnaliser_questions_experiences
)

from backend.app.services.pdf_extractor import (
    extraire_texte_pdf,
    extraire_liens_pdf
)
from backend.app.services.cv_analyzer import construire_profil_candidat


def main():

    # 1. Recuperer le chemin du CV
    chemin = input("Chemin du CV PDF : ").strip().strip('"')
    fichier = Path(chemin)

    if not fichier.is_file():
        print("Erreur : fichier introuvable.")
        return

    # 2. Lire et extraire le contenu du PDF
    contenu = fichier.read_bytes()

    texte, nb_pages, pages_ocr, pages_vides = extraire_texte_pdf(contenu)
    liens_pdf = extraire_liens_pdf(contenu)

    # 3. Construire le profil candidat
    profil = construire_profil_candidat(texte, liens_pdf)


    # Offre fictive pour tester le matching
    offre = OffreEmploi(
        titre="Data Scientist Junior",
        description=(
            "Analyse de données et développement "
            "de modèles de Machine Learning."
        ),
        competences_obligatoires=[
            "python",
            "sql",
            "machine learning",
            "spark"
        ],
        competences_souhaitees=[
            "fastapi",
            "mlflow",
            "airflow"
        ]
    )

    # Comparer le profil extrait du PDF avec l'offre
    resultat_matching = comparer_candidat_offre(
        profil["competences"],
        offre
    )


    # Récupérer les sections du CV
    sections = extraire_sections(texte)

    # 4. Afficher le bilan general
    print("\n=== PROFIL CANDIDAT ===")
    print("Pages :", nb_pages)
    print("OCR utilise :", bool(pages_ocr))
    print("Competences :", len(profil["competences"]))
    print("Domaines probables :", profil["domaines_probables"])

    print("Formations :", len(profil["formations"]))
    print("Experiences :", len(profil["experiences"]))
    print("Projets :", len(profil["projets"]))

    # 5. Afficher les formations
    print("\n=== FORMATIONS ===")

    for formation in profil["formations"]:
        print("Intitule :", formation["intitule"])
        print("Periode :", formation["periode"])
        print("---")

    # 6. Afficher les experiences
    print("\n=== EXPERIENCES ===")

    for experience in profil["experiences"]:
        print("Entreprise :", experience["entreprise"])
        print("Poste :", experience["poste"])
        print("Missions :", len(experience["missions"]))
        print("---")

    # 7. Afficher les projets
    print("\n=== PROJETS ===")

    for projet in profil["projets"]:
        print("Projet :", projet["nom"])
        print("Annee :", projet["annee"])
        print("Technologies :", projet["technologies"])
        print("Realisations :", len(projet["realisations"]))
        print("---")


    
    # 8. Vérifier les compétences déclarées
    print("\n=== COMPETENCES DECLAREES ===")

    texte_competences = sections["competences"]

    print("\nContenu original de la rubrique :")
    print(texte_competences or "Rubrique vide ou non détectée")

    print("\nCompétences extraites :")

    for competence in profil["competences"]:
        print("-", competence)

    print(
        "\nNombre de compétences :",
        len(profil["competences"])
    )


    print("\n=== MATCHING CANDIDAT / OFFRE ===")

    print("Offre :", resultat_matching["titre_offre"])

    print(
        "Score obligatoire :",
        resultat_matching["score_obligatoire"]
    )

    print(
        "Score souhaite :",
        resultat_matching["score_souhaite"]
    )

    print("\nCompetences obligatoires correspondantes :")
    print(
        resultat_matching[
            "competences_obligatoires_correspondantes"
        ]
    )

    print("\nCompetences obligatoires non declarees :")
    print(
        resultat_matching[
            "competences_obligatoires_manquantes"
        ]
    )

    print("\nCompetences souhaitees correspondantes :")
    print(
        resultat_matching[
            "competences_souhaitees_correspondantes"
        ]
    )

    print("\nCompetences souhaitees non declarees :")
    print(
        resultat_matching[
            "competences_souhaitees_manquantes"
        ]
    )

    # 1. Generer les questions generiques
    questions = generer_questions_entretien(
        resultat_matching
    )

    # 2. Personnaliser avec les projets
    questions = personnaliser_questions_projets(
        questions,
        profil
    )

    # 3. Personnaliser avec les experiences
    questions = personnaliser_questions_experiences(
        questions,
        profil
    )

    # 4. Afficher les questions
    print("\n=== QUESTIONS D'ENTRETIEN ===")

    for numero, question in enumerate(questions, start=1):

        print(f"\nQuestion {numero}")

        print("Competence :", question["competence"])

        print("Type :", question["type"])

        print(
            "Source :",
            question.get("source", "generique")
        )

        print("Question :", question["question"])




if __name__ == "__main__":
    main()
