
from backend.app.services.sections_parser import extraire_sections


texte_cv = """
FORMATION
ENSIAS - Ingenieur en Intelligence Artificielle
2024 - 2027

EXPERIENCES PROFESSIONNELLES
Data Analyst Intern - Entreprise ABC
Analyse de donnees avec Python

PROJETS
Classification du trafic web
Machine Learning et Scikit-learn

COMPÉTENCES TECHNIQUES
Python, SQL, Pandas
FastAPI, Scikit-learn, PyTorch

LANGUES
Francais, Anglais
"""


# 1. Extraire les sections
sections = extraire_sections(texte_cv)


# 2. Afficher les résultats
for nom, contenu in sections.items():
    print(f"\n=== {nom.upper()} ===")
    print(contenu)


# 3. Vérifier les anciennes sections
assert "ENSIAS" in sections["formations"]

assert "Data Analyst" in sections["experiences"]

assert "Classification du trafic" in sections["projets"]


# 4. Vérifier la nouvelle section Compétences
assert "Python, SQL, Pandas" in sections["competences"]

assert "FastAPI" in sections["competences"]

assert "PyTorch" in sections["competences"]


# 5. Vérifier l'absence de mélange
assert "Francais, Anglais" not in sections["competences"]

assert "Python, SQL, Pandas" not in sections["projets"]


print("\nTous les tests sont réussis !")
