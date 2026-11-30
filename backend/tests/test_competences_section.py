
from backend.app.services.cv_analyzer import construire_profil_candidat


# CV fictif
texte = """
Amine Test

EXPERIENCES PROFESSIONNELLES
Entreprise ABC                    2023 – 2024
Data Scientist                    Rabat, Maroc
• Développement de modèles avec Python et PyTorch.
• Utilisation du Machine Learning.

COMPETENCES TECHNIQUES
SQL, Pandas, Excel

LANGUES
Francais, Anglais
"""

# Construire le profil
profil = construire_profil_candidat(texte, [])

competences = profil["competences"]

print("Competences declarees :", competences)


# 1. Compétences présentes dans la rubrique
assert "sql" in competences
assert "pandas" in competences
assert "excel" in competences


# 2. Compétences présentes uniquement dans l'expérience
assert "python" not in competences
assert "pytorch" not in competences
assert "machine learning" not in competences


# 3. Les langues ne doivent pas devenir des compétences
assert "francais" not in competences
assert "anglais" not in competences

print("Tous les tests sont reussis !")
