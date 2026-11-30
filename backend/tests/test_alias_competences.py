
from backend.app.services.cv_parser import extraire_competences


texte = """
J'ai utilise sklearn pour un projet
d'apprentissage automatique.

J'ai egalement travaille avec
Natural Language Processing.

Voici mon profil GitHub.
"""

resultat = extraire_competences(texte)

print("Competences detectees :", resultat)

# Verifier les synonymes
assert "scikit-learn" in resultat
assert "machine learning" in resultat
assert "nlp" in resultat

# Eviter les doublons et les faux positifs
assert "sklearn" not in resultat
assert "git" not in resultat

print("Tous les tests de synonymes sont reussis !")
