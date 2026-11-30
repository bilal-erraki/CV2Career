
from fastapi.testclient import TestClient

from backend.app.main import app


client = TestClient(app)


# 1. Préparer les données de la requête
donnees = {
    "competences_candidat": [
        "python",
        "scikit-learn",
        "docker"
    ],
    "offre": {
        "titre": "Machine Learning Engineer",
        "description": "Développement de modèles ML.",
        "competences_obligatoires": [
            "python",
            "sklearn"
        ],
        "competences_souhaitees": [
            "docker",
            "spark"
        ]
    }
}


# 2. Envoyer une requête POST
reponse = client.post(
    "/matching/competences",
    json=donnees
)


# 3. Vérifier le code HTTP
assert reponse.status_code == 200


# 4. Récupérer la réponse JSON
resultat = reponse.json()

print("\n=== RESULTAT API ===")
print(resultat)


# 5. Vérifier les scores
assert resultat["score_obligatoire"] == 100.0
assert resultat["score_souhaite"] == 50.0


# 6. Vérifier la normalisation des synonymes
assert "scikit-learn" in resultat[
    "competences_obligatoires_correspondantes"
]


# 7. Vérifier la compétence manquante
assert resultat[
    "competences_souhaitees_manquantes"
] == ["spark"]


# 8. Vérifier le rejet de données incorrectes
donnees_invalides = {
    **donnees,
    "competences_candidat": "python"
}

reponse_invalide = client.post(
    "/matching/competences",
    json=donnees_invalides
)

assert reponse_invalide.status_code == 422


print("\nTous les tests API sont reussis !")
