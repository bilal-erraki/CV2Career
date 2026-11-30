
from backend.app.services.project_parser import extraire_projets


texte = """
RetinaScan – Classification et déploiement de modèles IA     2026
Python, TensorFlow, DVC, MLflow, FastAPI, Streamlit
• Conception d'un pipeline sur APTOS 2019
avec DVC, MLflow et pytest.
• Déploiement d'une API avec FastAPI et Streamlit.

Projet de prédiction des ventes     2025
Python, Pandas, Scikit-learn
• Préparation et nettoyage des données.
• Entraînement d'un modèle de régression.
"""

resultat = extraire_projets(texte)

for projet in resultat:
    print("\nProjet :", projet["nom"])
    print("Année :", projet["annee"])
    print("Technologies :", projet["technologies"])
    print("Réalisations :", projet["realisations"])

# Vérifier le nombre de projets
assert len(resultat) == 2

# Vérifier RetinaScan
assert "RetinaScan" in resultat[0]["nom"]
assert resultat[0]["annee"] == 2026
assert "TensorFlow" in resultat[0]["technologies"]
assert len(resultat[0]["realisations"]) == 2

# Vérifier les lignes multiples
assert "avec DVC, MLflow" in resultat[0]["realisations"][0]

# Vérifier le deuxième projet
assert resultat[1]["annee"] == 2025
assert len(resultat[1]["realisations"]) == 2

print("\nTous les tests sont réussis !")
