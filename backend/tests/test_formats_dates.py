
from backend.app.services.experience_parser import extraire_experiences


# CV fictif avec deux formats de dates differents
texte = """
Entreprise Alpha                    2023 – 2024
Developpeur Python                  Rabat, Maroc
• Developpement d'une API REST.

Entreprise Beta                     Mars 2025 – Présent
Data Scientist                      À distance
• Analyse de donnees avec Python.
"""

# Extraire les experiences
experiences = extraire_experiences(texte)

print("Nombre d'experiences :", len(experiences))

for experience in experiences:
    print("Entreprise :", experience["entreprise"])
    print("Periode :", experience["periode"])
    print("---")


# Verifier que les deux experiences sont reconnues
assert len(experiences) == 2

assert experiences[0]["periode"] == "2023 – 2024"

assert experiences[1]["periode"] == "Mars 2025 – Présent"

print("Tous les tests de dates sont reussis !")
