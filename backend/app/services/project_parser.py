
import re


# 1. Identifier un titre de projet suivi d'une annee
MOTIF_PROJET = re.compile(
    r"^(?P<nom>.+?)(?:"
    r"\s+[-–—]\s+(?P<annee_tiret>(?:19|20)\d{2})"
    r"|\s{2,}(?P<annee_espace>(?:19|20)\d{2})"
    r"|\s*\((?P<annee_parentheses>(?:19|20)\d{2})\)"
    r")$"
)


# 2. Reconnaitre les differents types de puces
MOTIF_PUCE = re.compile(
    r"^(?:[•▪●◦]\s*|[-*–—]\s+)"
)


def est_realisation(ligne: str) -> bool:
    """Verifier si une ligne commence par une puce."""

    return MOTIF_PUCE.match(ligne) is not None


def extraire_projets(texte: str) -> list[dict]:

    projets = []
    projet_actuel = None

    for ligne in texte.splitlines():

        ligne = ligne.strip()

        if not ligne:
            continue

        # 1. Rechercher le debut d'un nouveau projet
        # Une realisation ne doit pas devenir un projet
        if est_realisation(ligne):

            correspondance = None

        else:

            correspondance = MOTIF_PROJET.match(ligne)

        if correspondance:

            if projet_actuel is not None:
                projets.append(projet_actuel)

            # Recuperer l'annee selon le format detecte
            annee = (
                correspondance.group("annee_tiret")
                or correspondance.group("annee_espace")
                or correspondance.group("annee_parentheses")
            )

            projet_actuel = {
                "nom": correspondance.group("nom").strip(),
                "annee": int(annee),
                "technologies": [],
                "details": [],
                "realisations": []
            }

            continue

        if projet_actuel is None:
            continue

        # 2. Detecter une nouvelle realisation
        if est_realisation(ligne):

            realisation = MOTIF_PUCE.sub(
                "",
                ligne,
                count=1
            ).strip()

            if realisation:
                projet_actuel["realisations"].append(
                    realisation
                )

        # 3. Completer une realisation sur plusieurs lignes
        elif projet_actuel["realisations"]:

            projet_actuel["realisations"][-1] += " " + ligne

        # 4. Identifier les technologies
        elif not projet_actuel["technologies"] and "," in ligne:

            projet_actuel["technologies"] = [
                technologie.strip()
                for technologie in ligne.split(",")
                if technologie.strip()
            ]

        # 5. Conserver les autres descriptions
        else:

            projet_actuel["details"].append(ligne)

    # Enregistrer le dernier projet
    if projet_actuel is not None:
        projets.append(projet_actuel)

    return projets
