
from backend.app.services.experience_parser import extraire_experiences


texte = """
Entreprise Alpha                  2023 – 2024
Développeur Python               Rabat, Maroc
• Maintenance d'une application durant la période 2023 – 2024
• Développement d'une API REST.

Entreprise Beta                   Mars 2025 – Présent
Data Scientist                    À distance
• Analyse de données avec Python.
"""

experiences = extraire_experiences(texte)

print("Nombre d'experiences :", len(experiences))

for experience in experiences:
    print("Entreprise :", experience["entreprise"])

# Il doit y avoir exactement deux experiences
assert len(experiences) == 2

# La premiere mission ne doit pas devenir une entreprise
assert experiences[0]["entreprise"] == "Entreprise Alpha"

assert len(experiences[0]["missions"]) == 2

assert "Maintenance" in experiences[0]["missions"][0]

print("Test des faux positifs reussi !")
