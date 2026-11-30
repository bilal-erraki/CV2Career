
from backend.app.services.formation_parser import extraire_formations


texte = """
ENSIAS - Ecole Nationale Superieure 2024 – Présent
Cycle ingenieur en Intelligence Artificielle

Classes Preparatoires (CPGE) 2021 – 2023
Preparation aux concours des grandes ecoles
"""

resultat = extraire_formations(texte)

for formation in resultat:
    print(formation)
    print("---")


assert len(resultat) == 2

assert "ENSIAS" in resultat[0]["intitule"]
assert resultat[0]["periode"] == "2024 – Présent"
assert "Intelligence Artificielle" in resultat[0]["description"]

assert "CPGE" in resultat[1]["intitule"]
assert resultat[1]["periode"] == "2021 – 2023"

print("Tous les tests sont reussis !")


# Vérifier le nettoyage des espaces

texte_test = """
ENSIAS – Ecole Nationale Superieure        2024 – Présent
Cycle ingenieur en Intelligence Artificielle              Rabat, Maroc
"""

resultat_test = extraire_formations(texte_test)

description = resultat_test[0]["description"]

print("Description nettoyee :", description)

assert description == (
    "Cycle ingenieur en Intelligence Artificielle Rabat, Maroc"
)

print("Test de nettoyage reussi !")
