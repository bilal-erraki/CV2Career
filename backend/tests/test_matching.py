
from backend.app.services.matching import comparer_competences


# Test 1 : Correspondance partielle
candidat = ["python", "pandas", "sql"]
offre = ["python", "sql", "fastapi"]

resultat = comparer_competences(candidat, offre)

print("\n=== TEST 1 ===")
print(resultat)

assert resultat["score"] == 66.67
assert resultat["competences_correspondantes"] == [
    "python", "sql"
]
assert resultat["competences_manquantes"] == ["fastapi"]


# Test 2 : Correspondance complete
resultat = comparer_competences(
    ["python", "sql", "fastapi"],
    ["python", "sql"]
)

assert resultat["score"] == 100.0
assert resultat["competences_manquantes"] == []


# Test 3 : Aucune correspondance
resultat = comparer_competences(
    ["java", "spring"],
    ["python", "pandas"]
)

assert resultat["score"] == 0.0


# Test 4 : Aucune competence requise
resultat = comparer_competences(
    ["python"],
    []
)

assert resultat["score"] is None


# Test 5 : Gestion des doublons et majuscules
resultat = comparer_competences(
    ["Python", "PYTHON", " SQL "],
    ["python", "sql"]
)

assert resultat["score"] == 100.0


print("\nTous les tests de matching sont reussis !")
