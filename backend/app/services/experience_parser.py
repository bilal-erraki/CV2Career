
import re


# 1. Noms des mois francais
MOIS = (
    r"(?:janv(?:ier)?|f[ée]vr(?:ier)?|mars|avr(?:il)?|"
    r"mai|juin|juil(?:let)?|ao[uû]t|sept(?:embre)?|"
    r"oct(?:obre)?|nov(?:embre)?|d[ée]c(?:embre)?)\.?"
)

# 2. Annee entre 1900 et 2099
ANNEE = r"(?:19|20)\d{2}"

# 3. Formats possibles pour le debut
DEBUT = rf"(?:{MOIS}\s*{ANNEE}|{MOIS}|{ANNEE})"

# 4. Formats possibles pour la fin
FIN = rf"(?:{MOIS}\s*{ANNEE}|{ANNEE}|pr[ée]sent|en\s+cours)"

# 5. Expression reguliere des periodes
MOTIF_PERIODE = re.compile(
    rf"(?P<periode>{DEBUT}\s*[-–—]\s*{FIN})\s*$",
    re.IGNORECASE
)

# 6. Expression reguliere des puces
MOTIF_PUCE = re.compile(
    r"^(?:[•▪●◦]\s*|[-*–—]\s+)"
)


def est_mission(ligne: str) -> bool:
    """Verifier si une ligne commence par une puce."""

    return MOTIF_PUCE.match(ligne) is not None


def regrouper_lignes_experiences(lignes: list[str]) -> list[str]:
    """Normaliser les experiences presentees sur plusieurs lignes."""

    lignes_regroupees = []

    for ligne in lignes:

        ligne = ligne.strip()

        if not ligne:
            continue

        # Cas d'une periode seule sur une ligne
        if (
            MOTIF_PERIODE.fullmatch(ligne)
            and lignes_regroupees
        ):

            ligne_precedente = lignes_regroupees[-1]

            if (
                not est_mission(ligne_precedente)
                and not MOTIF_PERIODE.search(ligne_precedente)
            ):

                # Chercher le format : Entreprise - Poste
                parties = re.split(
                    r"\s+[-–—]\s+",
                    ligne_precedente,
                    maxsplit=1
                )

                if (
                    len(parties) == 2
                    and parties[0].strip()
                    and parties[1].strip()
                ):

                    entreprise = parties[0].strip()
                    poste = parties[1].strip()

                    # Supprimer l'ancienne ligne
                    lignes_regroupees.pop()

                    # Ajouter l'entreprise avec sa periode
                    lignes_regroupees.append(
                        entreprise + " " + ligne
                    )

                    # Ajouter le poste separement
                    lignes_regroupees.append(poste)

                    continue

        lignes_regroupees.append(ligne)

    return lignes_regroupees


def extraire_experiences(texte: str) -> list[dict]:

    experiences = []
    experience_actuelle = None

    # Preparer les lignes
    lignes = texte.splitlines()

    lignes = regrouper_lignes_experiences(lignes)

    # Parcourir les lignes normalisees
    for ligne in lignes:

        ligne = ligne.strip()

        if not ligne:
            continue

        # Une mission ne doit pas commencer une experience
        if est_mission(ligne):

            correspondance = None

        else:

            correspondance = MOTIF_PERIODE.search(ligne)

        # Une nouvelle experience commence
        if correspondance:

            if experience_actuelle is not None:
                experiences.append(experience_actuelle)

            experience_actuelle = {
                "entreprise": ligne[:correspondance.start()].strip(),
                "periode": correspondance.group("periode"),
                "poste": None,
                "localisation": None,
                "details": [],
                "missions": []
            }

            continue

        if experience_actuelle is None:
            continue

        # Une mission commence par une puce
        if est_mission(ligne):

            mission = MOTIF_PUCE.sub(
                "",
                ligne,
                count=1
            ).strip()

            if mission:
                experience_actuelle["missions"].append(mission)

            continue

        # Recuperer le poste et la localisation
        if (
            experience_actuelle["poste"] is None
            and not experience_actuelle["missions"]
        ):

            parties = re.split(
                r"\s{2,}",
                ligne,
                maxsplit=1
            )

            experience_actuelle["poste"] = parties[0]

            if len(parties) > 1:

                experience_actuelle["localisation"] = parties[1]

            continue

        # Continuer une mission sur plusieurs lignes
        if experience_actuelle["missions"]:

            experience_actuelle["missions"][-1] += " " + ligne

        # Autres informations
        else:

            experience_actuelle["details"].append(ligne)

    # Ajouter la derniere experience
    if experience_actuelle is not None:
        experiences.append(experience_actuelle)

    return experiences
