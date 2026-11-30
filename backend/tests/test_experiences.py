
from backend.app.services.experience_parser import extraire_experiences


texte = """
Pulsaride Solutions                 Juil. – Août 2026
Stagiaire Data Scientist            À distance
Classification comportementale du trafic web
• Développement d'un pipeline d'analyse
des sessions avec Python.
• Entraînement de modèles Machine Learning.

Enhanced Technologies               Juil. – Août 2025
Stagiaire Ingénieur IA               Rabat, Maroc
• Développement d'une plateforme d'analyse de CV.
• Création d'API REST avec FastAPI.
"""

resultat = extraire_experiences(texte)

for experience in resultat:
    print("\nEntreprise :", experience["entreprise"])
    print("Poste :", experience["poste"])
    print("Période :", experience["periode"])
    print("Localisation :", experience["localisation"])
    print("Missions :", experience["missions"])

assert len(resultat) == 2

assert resultat[0]["entreprise"] == "Pulsaride Solutions"
assert resultat[0]["poste"] == "Stagiaire Data Scientist"
assert resultat[0]["localisation"] == "À distance"
assert len(resultat[0]["missions"]) == 2

assert "des sessions avec Python" in resultat[0]["missions"][0]

assert resultat[1]["entreprise"] == "Enhanced Technologies"
assert resultat[1]["poste"] == "Stagiaire Ingénieur IA"
assert len(resultat[1]["missions"]) == 2

print("\nTous les tests sont réussis !")
