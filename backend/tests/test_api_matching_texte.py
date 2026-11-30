
from fastapi.testclient import TestClient

from backend.app.main import app


client = TestClient(app)


# 1. Préparer une offre sous forme de texte
texte_offre = """
Data Scientist Junior

Nous recherchons un Data Scientist.

Missions
Développer des modèles avec TensorFlow.

Compétences obligatoires
Python, SQL, Scikit-learn

Compétences souhaitées
Docker, FastAPI
"""


# 2. Préparer la requête
donnees = {
    "competences_candidat": [
        "python",
        "sql",
        "sklearn",
        "docker"
    ],
    "texte_offre": texte_offre
}


# 3. Envoyer une requête HTTP
reponse = client.post(
    "/matching/texte",
    json=donnees
)

assert reponse.status_code == 200, reponse.text


# 4. Afficher le résultat
resultat = reponse.json()

print("\n=== MATCHING DEPUIS TEXTE ===")

for cle, valeur in resultat.items():
    print(f"{cle} : {valeur}")


# 5. Vérifier les scores
assert resultat["score_obligatoire"] == 100.0

assert resultat["score_souhaite"] == 50.0


# 6. Vérifier la normalisation des synonymes
assert "scikit-learn" in resultat[
    "competences_obligatoires_correspondantes"
]


# 7. Vérifier les compétences manquantes
assert resultat[
    "competences_souhaitees_manquantes"
] == ["fastapi"]


# 8. Vérifier qu'une mission n'est pas une exigence
assert "tensorflow" not in resultat[
    "competences_obligatoires_correspondantes"
]


# 9. Vérifier le rejet d'un mauvais type
donnees_invalides = {
    **donnees,
    "competences_candidat": "python"
}

reponse_invalide = client.post(
    "/matching/texte",
    json=donnees_invalides
)

assert reponse_invalide.status_code == 422


# 10. Vérifier une offre trop courte
reponse_courte = client.post(
    "/matching/texte",
    json={
        "competences_candidat": ["python"],
        "texte_offre": "Data Scientist Junior"
    }
)

assert reponse_courte.status_code == 400


print("\nTous les tests API texte sont réussis !")
