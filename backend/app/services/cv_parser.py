import re
import unicodedata
from urllib.parse import urlparse


COMPETENCES_CONNNUES = [
    "python",
    "sql",
    "pandas",
    "numpy",
    "scikit-learn",
    "sklearn",
    "machine learning",
    "deep learning",
    "data science",
    "analyse de données",
    "data analysis",
    "fastapi",
    "streamlit",
    "tensorflow",
    "pytorch",
    "nlp",
    "ocr",
    "tesseract",
    "langchain",
    "power bi",
    "excel",
    "git",
    "feature engineering",
    "séries temporelles",
    "analyse de graphes",
    "évaluation de modèles",
    "computer vision",
    "llm",
    "postgresql",
    "api rest",
    "docker",
    "dvc",
    "mlflow",
    "pytest",
    "airflow"
]



ALIASES_COMPETENCES = {
    "sklearn": "scikit-learn",
    "scikit learn": "scikit-learn",
    "apprentissage automatique": "machine learning",
    "apprentissage profond": "deep learning",
    "natural language processing": "nlp",
    "traitement automatique du langage": "nlp",
    "time series": "séries temporelles",
    "llms": "llm",
    "large language models": "llm",
    "rest api": "api rest",
}



def nettoyer_espaces(texte: str) -> str:
    return re.sub(r"\s+", " ", texte).strip()


def extraire_email(texte: str) -> str | None:
    match = re.search(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", texte)
    return match.group(0) if match else None


def extraire_telephone(texte: str) -> str | None:
    match = re.search(r"(\+?\d[\d\s\-]{7,}\d)", texte)
    return nettoyer_espaces(match.group(0)) if match else None



def extraire_liens(texte: str, liens_pdf: list[str]) -> dict:

    liens = {
        "linkedin": None,
        "github": None
    }

    # Récupérer également les URL écrites dans le texte
    urls_texte = re.findall(
        r'https?://[^\s<>"\']+',
        texte,
        re.IGNORECASE
    )

    # Regrouper les URL du PDF et du texte
    toutes_urls = liens_pdf + urls_texte

    for url in toutes_urls:

        url = url.rstrip(".,;:!?)")
        domaine = (urlparse(url).hostname or "").lower()

        if domaine == "linkedin.com" or domaine.endswith(".linkedin.com"):
            if liens["linkedin"] is None:
                liens["linkedin"] = url

        elif domaine == "github.com" or domaine.endswith(".github.com"):
            if liens["github"] is None:
                liens["github"] = url

    return liens





def normaliser_texte_recherche(texte: str) -> str:
    """Préparer le texte pour la recherche des compétences."""

    # Convertir en minuscules
    texte = texte.casefold()

    # Supprimer les différences d'accents
    texte = unicodedata.normalize("NFD", texte)

    texte = "".join(
        caractere
        for caractere in texte
        if unicodedata.category(caractere) != "Mn"
    )

    # Remplacer les espaces et sauts de ligne multiples
    texte = re.sub(r"\s+", " ", texte)

    return texte.strip()


def extraire_competences(texte: str) -> list[str]:

    texte_normalise = normaliser_texte_recherche(texte)

    competences_trouvees = set()

    # Compétences principales + synonymes
    termes = (
        set(COMPETENCES_CONNNUES)
        | set(ALIASES_COMPETENCES.keys())
    )

    for terme in termes:

        terme_normalise = normaliser_texte_recherche(terme)

        # Rechercher le terme complet
        motif = (
            r"(?<!\w)"
            + re.escape(terme_normalise)
            + r"(?!\w)"
        )

        if re.search(motif, texte_normalise):

            competence = ALIASES_COMPETENCES.get(
                terme,
                terme
            )

            competences_trouvees.add(competence)

    return sorted(competences_trouvees)






def proposer_domaines(competences: list[str]) -> list[str]:

    regles = {
        "Intelligence Artificielle / Data Science": {
            "machine learning": 2,
            "deep learning": 2,
            "feature engineering": 2,
            "scikit-learn": 2,
            "pytorch": 2,
            "tensorflow": 2,
            "nlp": 2,
            "llm": 2,
            "computer vision": 2,
            "python": 1
        },

        "Data Analysis": {
            "pandas": 2,
            "sql": 2,
            "data analysis": 2,
            "analyse de données": 2,
            "séries temporelles": 1,
            "excel": 1
        },

        "Développement Python": {
            "fastapi": 2,
            "api rest": 2,
            "streamlit": 2,
            "postgresql": 1,
            "python": 1
        }
    }

    domaines = []
    competences_set = set(competences)

    for domaine, poids in regles.items():

        # Compétences du candidat liées au domaine
        indices = competences_set.intersection(poids)

        # Calculer le score
        score = sum(poids[c] for c in indices)

        # Exiger au moins deux indices et un score de 3
        if len(indices) >= 2 and score >= 3:
            domaines.append(domaine)

    return domaines


def extraire_nom(texte: str) -> str | None:
    lignes = [ligne.strip() for ligne in texte.splitlines() if ligne.strip()]

    if not lignes:
        return None

    premiere_ligne = lignes[0]

    if len(premiere_ligne.split()) <= 5:
        return premiere_ligne

    return None



def analyser_cv_texte(
    texte: str,
    liens_pdf: list[str],
    texte_competences: str
) -> dict:

    # 1. Informations personnelles : CV complet
    nom = extraire_nom(texte)
    email = extraire_email(texte)
    telephone = extraire_telephone(texte)
    liens = extraire_liens(texte, liens_pdf)

    # 2. Compétences : rubrique Compétences uniquement
    competences = extraire_competences(texte_competences)

    # 3. Proposer les domaines selon ces compétences
    domaines = proposer_domaines(competences)

    return {
        "nom": nom,
        "email": email,
        "telephone": telephone,
        "liens": liens,
        "competences": competences,
        "domaines_probables": domaines
    }
