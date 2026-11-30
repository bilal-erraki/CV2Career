from backend.app.schemas import OffreEmploi

from backend.app.services.cv_parser import (
    ALIASES_COMPETENCES,
    COMPETENCES_CONNNUES,
    normaliser_texte_recherche
)



def comparer_competences(
    competences_candidat: list[str],
    competences_requises: list[str]
) -> dict:
    """Comparer les competences d'un candidat et d'une offre."""

    # 1. Normaliser les textes
    
    candidat = {
        normaliser_competence_matching(c)
        for c in competences_candidat
        if c.strip()
    }

    requises = {
        normaliser_competence_matching(c)
        for c in competences_requises
        if c.strip()
    }


    # 2. Trouver les correspondances
    correspondantes = candidat.intersection(requises)

    # 3. Identifier les competences manquantes
    manquantes = requises.difference(candidat)

    # 4. Calculer le score
    if requises:
        score = round(
            len(correspondantes) / len(requises) * 100,
            2
        )
    else:
        score = None

    # 5. Retourner le resultat
    return {
        "score": score,
        "competences_correspondantes": sorted(correspondantes),
        "competences_manquantes": sorted(manquantes)
    }



def normaliser_competence_matching(competence: str) -> str:

    terme = normaliser_texte_recherche(competence)

    for alias, nom_standard in ALIASES_COMPETENCES.items():
        if terme == normaliser_texte_recherche(alias):
            return nom_standard

    for nom in COMPETENCES_CONNNUES:
        if terme == normaliser_texte_recherche(nom):
            return nom

    return terme



def comparer_candidat_offre(
    competences_candidat: list[str],
    offre: OffreEmploi
) -> dict:
    """Comparer les compétences du candidat à celles de l'offre."""

    # 1. Comparer les compétences obligatoires
    obligatoires = comparer_competences(
        competences_candidat,
        offre.competences_obligatoires
    )

    # 2. Comparer les compétences souhaitées
    souhaitees = comparer_competences(
        competences_candidat,
        offre.competences_souhaitees
    )

    # 3. Construire le résultat
    return {
        "titre_offre": offre.titre,

        "score_obligatoire": obligatoires["score"],
        "score_souhaite": souhaitees["score"],

        "competences_obligatoires_correspondantes":
            obligatoires["competences_correspondantes"],

        "competences_obligatoires_manquantes":
            obligatoires["competences_manquantes"],

        "competences_souhaitees_correspondantes":
            souhaitees["competences_correspondantes"],

        "competences_souhaitees_manquantes":
            souhaitees["competences_manquantes"]
    }
