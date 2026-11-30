
import re


MOTIF_PERIODE = re.compile(
    r"(?:19|20)\d{2}\s*[-–—]\s*(?:(?:19|20)\d{2}|présent|present)",
    re.IGNORECASE
)


def nettoyer_espaces(texte: str) -> str:
    return re.sub(r"[ \t\u00A0]+", " ", texte).strip()


def regrouper_lignes_formations(lignes: list[str]) -> list[str]:
    """Associer un intitule a une periode sur deux lignes."""

    lignes_regroupees = []

    for ligne in lignes:

        ligne = ligne.strip()

        if not ligne:
            continue

        # Verifier si la ligne contient uniquement une periode
        if MOTIF_PERIODE.fullmatch(ligne) and lignes_regroupees:

            ligne_precedente = lignes_regroupees[-1]

            # Verifier que la ligne precedente ne contient
            # pas deja une periode et n'est pas une puce
            if (
                not MOTIF_PERIODE.search(ligne_precedente)
                and not ligne_precedente.startswith(
                    ("-", "•", "*", "–", "—")
                )
            ):

                lignes_regroupees[-1] = (
                    ligne_precedente + " " + ligne
                )

                continue

        lignes_regroupees.append(ligne)

    return lignes_regroupees


def extraire_formations(texte: str) -> list[dict]:

    formations = []
    formation_actuelle = None

    # Initialiser les lignes
    lignes = texte.splitlines()

    # Regrouper les intitules et les periodes
    lignes = regrouper_lignes_formations(lignes)

    # Parcourir les lignes regroupees
    for ligne in lignes:

        ligne = ligne.strip()

        if not ligne:
            continue

        # Rechercher une periode dans la ligne
        correspondance = MOTIF_PERIODE.search(ligne)

        if correspondance:

            # Enregistrer la formation precedente
            if formation_actuelle is not None:
                formations.append(formation_actuelle)

            # Commencer une nouvelle formation
            formation_actuelle = {
                "intitule": nettoyer_espaces(
                    ligne[:correspondance.start()]
                ),
                "periode": correspondance.group(),
                "description": ""
            }

        elif formation_actuelle is not None:

            formation_actuelle["description"] = nettoyer_espaces(
                formation_actuelle["description"] + " " + ligne
            )

    # Ajouter la derniere formation
    if formation_actuelle is not None:
        formations.append(formation_actuelle)

    return formations
