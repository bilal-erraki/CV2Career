from backend.app.schemas import OffreEmploi
import re

from backend.app.services.cv_parser import (
    extraire_competences,
    normaliser_texte_recherche
)


TITRES_OBLIGATOIRES = {
    "competences obligatoires",
    "competences requises",
    "competences exigees",
    "required skills"
}

TITRES_SOUHAITES = {
    "competences souhaitees",
    "competences appreciees",
    "atouts",
    "nice to have"
}

AUTRES_TITRES = {
    "missions",
    "responsabilites",
    "description",
    "profil recherche",
    "avantages",
    "localisation"
}



def extraire_competences_liste(texte: str) -> list[str]:
    """Extraire les compétences des listes d'une offre."""

    competences = set()

    for ligne in texte.splitlines():

        ligne = ligne.strip()

        if not ligne:
            continue

        # Cas 1 : liste séparée par des virgules
        if "," in ligne:
            elements = ligne.split(",")

        # Cas 2 : liste à puces
        elif re.match(r"^[-*•]\s+", ligne):
            elements = [
                re.sub(r"^[-*•]\s+", "", ligne)
            ]

        # Cas 3 : texte ordinaire
        else:
            competences.update(
                extraire_competences(ligne)
            )
            continue

        # Analyser chaque élément de la liste
        for element in elements:

            connues = extraire_competences(element)

            if connues:
                competences.update(connues)
                continue

            # Conserver certains termes inconnus
            terme = normaliser_texte_recherche(
                element.strip(" •-*")
            )

            if (
                1 <= len(terme.split()) <= 2
                and re.fullmatch(
                    r"[a-z0-9][a-z0-9 .+#/-]{0,49}",
                    terme
                )
            ):
                competences.add(terme)

    return sorted(competences)


def extraire_competences_offre(texte: str) -> dict:


    # 1. Identifier les titres des rubriques
    titres = {
        normaliser_texte_recherche(ligne).strip(" :")
        for ligne in texte.splitlines()
        if ligne.strip()
    }

    # 2. Vérifier la présence de rubriques explicites
    rubriques_connues = (
        TITRES_OBLIGATOIRES
        | TITRES_SOUHAITES
    )

    contient_rubriques = bool(
        titres.intersection(rubriques_connues)
    )

    # 3. Sans rubrique, analyser les phrases
    if not contient_rubriques:
        return extraire_competences_phrases(texte)


    sections = {
        "obligatoires": [],
        "souhaitees": []
    }

    section_active = None

    # 1. Parcourir les lignes de l'offre
    for ligne in texte.splitlines():

        ligne = ligne.strip()

        if not ligne:
            continue

        # Normaliser le titre pour le comparer
        titre = normaliser_texte_recherche(ligne)
        titre = titre.strip(" :")

        # 2. Identifier les rubriques
        if titre in TITRES_OBLIGATOIRES:
            section_active = "obligatoires"
            continue

        if titre in TITRES_SOUHAITES:
            section_active = "souhaitees"
            continue

        # 3. Arrêter la section si nécessaire
        if titre in AUTRES_TITRES:
            section_active = None
            continue

        # 4. Conserver le contenu de la rubrique
        if section_active:
            sections[section_active].append(ligne)

    # 5. Extraire les compétences dans chaque rubrique
    
    obligatoires = extraire_competences_liste(
        "\n".join(sections["obligatoires"])
    )

    souhaitees = extraire_competences_liste(
        "\n".join(sections["souhaitees"])
    )

    return {
        "competences_obligatoires": obligatoires,
        "competences_souhaitees": souhaitees
    }


def nettoyer_texte_offre(texte: str) -> str:
    """Nettoyer les titres Markdown d'une offre."""

    # Supprimer les symboles des titres Markdown
    texte = re.sub(
        r"(?m)^[ \t]*#{1,6}[ \t]+",
        "",
        texte
    )

    return texte.strip()



def construire_offre_depuis_texte(texte: str) -> OffreEmploi:
    """Construire une offre structuree a partir de son texte."""

    texte = nettoyer_texte_offre(texte)

    # 1. Recuperer les lignes non vides
    lignes = [
        ligne.strip()
        for ligne in texte.splitlines()
        if ligne.strip()
    ]

    # 2. Verifier que l'offre contient suffisamment de texte
    if len(lignes) < 2:
        raise ValueError(
            "L'offre doit contenir un titre et une description."
        )

    # 3. Extraire le titre et la description
    titre = lignes[0]
    description = "\n".join(lignes[1:])

    # 4. Extraire les competences
    competences = extraire_competences_offre(texte)

    # 5. Construire l'objet Pydantic
    offre = OffreEmploi(
        titre=titre,
        description=description,
        competences_obligatoires=competences[
            "competences_obligatoires"
        ],
        competences_souhaitees=competences[
            "competences_souhaitees"
        ]
    )

    # 6. Verifier que des competences ont ete detectees
    if (
        not offre.competences_obligatoires
        and not offre.competences_souhaitees
    ):
        raise ValueError(
            "Aucune competence n'a ete detectee "
            "dans l'offre d'emploi."
        )

    return offre



def extraire_competences_phrases(texte: str) -> dict:
    """Identifier les exigences explicites dans les phrases."""

    obligatoires = set()
    souhaitees = set()

    indices_obligatoires = [
        r"\bmaitris\w*\b",
        r"\bindispensabl\w*\b",
        r"\bobligatoir\w*\b",
        r"\brequis\w*\b",
        r"\bexig\w*\b"
    ]

    indices_souhaites = [
        r"\bserait un plus\b",
        r"\best un plus\b",
        r"\bun atout\b",
        r"\bsouhait\w*\b",
        r"\bappreci\w*\b"
    ]

    # Separer le texte en phrases ou lignes
    
    phrases = re.split(
        r"(?<=[.!?])\s+|\n+|;\s*|,\s*mais\s+",
        texte,
        flags=re.IGNORECASE
    )


    for phrase in phrases:

        phrase_normalisee = normaliser_texte_recherche(
            phrase
        )

        # Rechercher les competences connues
        competences = extraire_competences(phrase)

        if not competences:
            continue

        # Verifier les indices de competences souhaitees
        est_souhaitee = any(
            re.search(motif, phrase_normalisee)
            for motif in indices_souhaites
        )

        # Verifier les indices de competences obligatoires
        est_obligatoire = any(
            re.search(motif, phrase_normalisee)
            for motif in indices_obligatoires
        )

        if est_souhaitee:
            souhaitees.update(competences)

        elif est_obligatoire:
            obligatoires.update(competences)

    # Eviter qu'une competence soit dans les deux listes
    souhaitees.difference_update(obligatoires)

    return {
        "competences_obligatoires": sorted(obligatoires),
        "competences_souhaitees": sorted(souhaitees)
    }
