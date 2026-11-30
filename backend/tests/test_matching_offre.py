
from backend.app.schemas import OffreEmploi

from backend.app.services.matching import comparer_candidat_offre


# 1. Créer une offre d'emploi
offre = OffreEmploi(
    titre="Data Scientist Junior",
    description="Analyse des données et Machine Learning.",
    competences_obligatoires=[
        "python",
        "sql",
        "machine learning"
    ],
    competences_souhaitees=[
        "docker",
        "fastapi"
    ]
)


# 2. Définir les compétences d'un candidat
competences_candidat = [
    "python",
    "sql",
    "docker",
    "pandas"
]


# 3. Comparer le candidat avec l'offre
resultat = comparer_candidat_offre(
    competences_candidat,
    offre
)


# 4. Afficher les résultats
print("\n=== RESULTAT DU MATCHING ===")

for cle, valeur in resultat.items():
    print(f"{cle} : {valeur}")


# 5. Vérifier les scores
assert resultat["score_obligatoire"] == 66.67

assert resultat["score_souhaite"] == 50.0


# 6. Vérifier les compétences obligatoires
assert resultat[
    "competences_obligatoires_correspondantes"
] == ["python", "sql"]

assert resultat[
    "competences_obligatoires_manquantes"
] == ["machine learning"]


# 7. Vérifier les compétences souhaitées
assert resultat[
    "competences_souhaitees_correspondantes"
] == ["docker"]

assert resultat[
    "competences_souhaitees_manquantes"
] == ["fastapi"]


# 8. Offre sans compétences souhaitées
offre_simple = OffreEmploi(
    titre="Développeur Python",
    description="Développement backend.",
    competences_obligatoires=["python"]
)

resultat_simple = comparer_candidat_offre(
    ["python"],
    offre_simple
)

assert resultat_simple["score_obligatoire"] == 100.0
assert resultat_simple["score_souhaite"] is None


print("\nTous les tests de matching offre sont réussis !")
