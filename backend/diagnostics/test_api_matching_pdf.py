
from pathlib import Path
from fastapi.testclient import TestClient

from backend.app.main import app


client = TestClient(app)


# 1. Recuperer le chemin du CV
chemin = Path(
    input("Chemin du CV PDF : ").strip().strip('"')
)

assert chemin.is_file(), "Fichier PDF introuvable"


# 2. Preparer l'offre d'emploi
texte_offre = """
Data Scientist Junior

Nous recherchons un Data Scientist.

Compétences obligatoires
Python, SQL, Scikit-learn

Compétences souhaitées
Docker, Airflow
"""


# 3. Envoyer le PDF et l'offre dans une seule requete
with chemin.open("rb") as fichier:
    reponse = client.post(
        "/matching/pdf",
        files={
            "file": (
                chemin.name,
                fichier,
                "application/pdf"
            )
        },
        data={
            "texte_offre": texte_offre
        }
    )


# 4. Verifier le code HTTP
print("\nCode HTTP :", reponse.status_code)

assert reponse.status_code == 200, reponse.text


# 5. Recuperer le resultat
resultat = reponse.json()

print("\n=== MATCHING PDF / OFFRE ===")

for cle, valeur in resultat.items():
    print(f"{cle} : {valeur}")


# 6. Verifier les scores attendus
assert resultat["score_obligatoire"] == 100.0

assert resultat["score_souhaite"] == 50.0


# 7. Verifier les competences non declarees
assert resultat[
    "competences_souhaitees_manquantes"
] == ["airflow"]


print("\nTous les tests API PDF sont reussis !")
