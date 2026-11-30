
import re
import unicodedata


# Titres des sections à extraire
TITRES_SECTIONS = {
    "formations": [
        "formation",
        "formations",
        "formation academique",
        "education"
    ],

    "experiences": [
        "experience",
        "experiences",
        "experience professionnelle",
        "experiences professionnelles",
        "stages"
    ],

    "projets": [
        "projets",
        "projets academiques",
        "projets personnels"
    ],

    "competences": [
        "competences",
        "competences techniques",
        "competences informatiques",
        "technical skills",
        "skills"
    ]
}


# Titres qui arrêtent l'extraction d'une section
AUTRES_TITRES = [
    "langues",
    "certifications",
    "profil",
    "contact",
    "centres d'interet"
]


def normaliser_titre(texte: str) -> str:

    texte = texte.lower().strip()

    texte = unicodedata.normalize("NFD", texte)

    texte = "".join(
        c for c in texte
        if unicodedata.category(c) != "Mn"
    )

    texte = re.sub(r"\s+", " ", texte)

    return texte.strip(" :")


def extraire_sections(texte: str) -> dict:

    sections = {
        "formations": [],
        "experiences": [],
        "projets": [],
        "competences": []
    }

    section_active = None

    for ligne in texte.splitlines():

        ligne = ligne.strip()

        if not ligne:
            continue

        titre = normaliser_titre(ligne)

        section_trouvee = None

        # Chercher si la ligne est un titre connu
        for categorie, titres in TITRES_SECTIONS.items():

            if titre in titres:
                section_trouvee = categorie
                break

        # Commencer une nouvelle section
        if section_trouvee:
            section_active = section_trouvee
            continue

        # Arrêter la section en cours
        if titre in AUTRES_TITRES:
            section_active = None
            continue

        # Ajouter la ligne à la section active
        if section_active:
            sections[section_active].append(ligne)

    # Convertir les listes de lignes en texte
    return {
        cle: "\n".join(lignes)
        for cle, lignes in sections.items()
    }
