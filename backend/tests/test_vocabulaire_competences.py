
from backend.app.services.cv_parser import extraire_competences


# Texte inspiré de la rubrique Compétences de notre CV
texte = """
Programmation et données : Python, SQL, pandas

Machine Learning et analyse : scikit-learn,
Machine Learning, Feature Engineering,
séries temporelles, analyse de
graphes, évaluation de modèles

Intelligence Artificielle et Deep Learning :
PyTorch, TensorFlow, NLP, Computer Vision, LLMs

Backend et bases de données :
FastAPI, PostgreSQL, API REST

Outils : Git, Docker (notions),
DVC, MLflow, pytest, Streamlit
"""

competences = extraire_competences(texte)

print("\n=== COMPETENCES EXTRAITES ===")

for competence in competences:
    print("-", competence)

print("\nTotal :", len(competences))


# Vérifier les compétences précédemment manquantes
attendues = [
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
]

for competence in attendues:
    assert competence in competences, (
        f"Compétence non détectée : {competence}"
    )


# Vérifier les synonymes
assert extraire_competences(
    "sklearn, Scikit Learn"
) == ["scikit-learn"]


# Vérifier l'absence de faux positif
assert "git" not in extraire_competences(
    "Voici mon profil GitHub"
)

print("\nTous les tests du vocabulaire sont réussis !")
