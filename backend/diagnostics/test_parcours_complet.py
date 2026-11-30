
from pathlib import Path

from fastapi.testclient import TestClient

from backend.app.main import app


client = TestClient(app)


# Rechercher la liste des competences dans la reponse JSON
def trouver_competences(donnees):

    if isinstance(donnees, dict):

        competences = donnees.get("competences")

        if isinstance(competences, list):
            if all(isinstance(c, str) for c in competences):
                return competences

        for valeur in donnees.values():
            resultat = trouver_competences(valeur)

            if resultat is not None:
                return resultat

    elif isinstance(donnees, list):

        for valeur in donnees:
            resultat = trouver_competences(valeur)

            if resultat is not None:
                return resultat

    return None


# 1. Lire le chemin du CV
chemin = Path(
    input("Chemin du CV PDF : ").strip().strip('"')
)

assert chemin.is_file(), "Fichier PDF introuvable"


# 2. Envoyer le CV a notre API existante
with chemin.open("rb") as fichier:

    reponse_cv = client.post(
        "/cv/upload",
        files={
            "file": (
                chemin.name,
                fichier,
                "application/pdf"
            )
        }
    )

assert reponse_cv.status_code == 200, reponse_cv.text


# 3. Recuperer les competences extraites
competences = trouver_competences(reponse_cv.json())

assert competences is not None, (
    "Liste des competences introuvable dans la reponse"
)

print("\n=== COMPETENCES DU CV ===")
print(competences)


# 4. Preparer une offre fictive
texte_offre = """
Data Scientist Junior

Nous recherchons un Data Scientist.

Compétences obligatoires
Python, SQL, Scikit-learn

Compétences souhaitées
Docker, Airflow
"""


# 5. Envoyer les competences et l'offre au matching
reponse_matching = client.post(
    "/matching/texte",
    json={
        "competences_candidat": competences,
        "texte_offre": texte_offre
    }
)

assert reponse_matching.status_code == 200, (
    reponse_matching.text
)


# 6. Afficher le resultat
resultat = reponse_matching.json()

# Vérifier la couverture des exigences
assert resultat["score_obligatoire"] == 100.0

assert resultat["score_souhaite"] == 50.0

# Airflow doit être reconnu comme exigence,
# même s'il n'est pas déclaré dans le CV
assert resultat[
    "competences_souhaitees_manquantes"
] == ["airflow"]

print("\n=== RESULTAT DU MATCHING ===")

for cle, valeur in resultat.items():
    print(f"{cle} : {valeur}")


print("\nParcours complet execute avec succes !")
