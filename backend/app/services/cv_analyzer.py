
from backend.app.services.cv_parser import analyser_cv_texte
from backend.app.services.sections_parser import extraire_sections
from backend.app.services.formation_parser import extraire_formations
from backend.app.services.experience_parser import extraire_experiences
from backend.app.services.project_parser import extraire_projets


def construire_profil_candidat(
    texte: str,
    liens_pdf: list[str]
) -> dict:

    
    # 1. Séparer les sections du CV
    sections = extraire_sections(texte)

    # 2. Récupérer uniquement la rubrique Compétences
    texte_competences = sections["competences"]

    # 3. Analyser les informations générales
    informations = analyser_cv_texte(
        texte,
        liens_pdf,
        texte_competences
    )


    # 4. Extraire les informations détaillées
    formations = extraire_formations(sections["formations"])

    experiences = extraire_experiences(sections["experiences"])

    projets = extraire_projets(sections["projets"])

    # 5. Construire le profil candidat
    profil = {
        "identite": {
            "nom": informations["nom"],
            "email": informations["email"],
            "telephone": informations["telephone"],
            "liens": informations["liens"]
        },
        "competences": informations["competences"],
        "domaines_probables": informations["domaines_probables"],
        "formations": formations,
        "experiences": experiences,
        "projets": projets
    }

    return profil
