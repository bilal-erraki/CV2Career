
from backend.app.services.matching import comparer_competences


# Test 1 : Synonymes
candidat = [
    "scikit-learn",
    "nlp",
    "api rest"
]

offre = [
    "sklearn",
    "Natural Language Processing",
    "REST API"
]

resultat = comparer_competences(candidat, offre)

print("\n=== MATCHING AVEC SYNONYMES ===")
print(resultat)

assert resultat["score"] == 100.0

assert resultat["competences_correspondantes"] == [
    "api rest",
    "nlp",
    "scikit-learn"
]

assert resultat["competences_manquantes"] == []


# Test 2 : Ne pas compter deux fois un synonyme
resultat = comparer_competences(
    ["scikit-learn"],
    ["sklearn", "scikit-learn"]
)

assert resultat["score"] == 100.0
assert len(resultat["competences_correspondantes"]) == 1


# Test 3 : Deux compétences différentes
resultat = comparer_competences(
    ["python"],
    ["spark"]
)

assert resultat["score"] == 0.0


# Test 4 : Accents et majuscules
resultat = comparer_competences(
    ["séries temporelles"],
    ["SERIES TEMPORELLES"]
)

assert resultat["score"] == 100.0


print("\nTous les tests de synonymes sont réussis !")
