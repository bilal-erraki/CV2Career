
from backend.app.services.cv_parser import proposer_domaines


# Test 1 : Python seul
resultat1 = proposer_domaines(["python"])

assert resultat1 == []


# Test 2 : Profil Intelligence Artificielle
resultat2 = proposer_domaines([
    "python",
    "machine learning",
    "scikit-learn"
])

assert "Intelligence Artificielle / Data Science" in resultat2


# Test 3 : Profil Data Analysis
resultat3 = proposer_domaines([
    "sql",
    "pandas",
    "excel"
])

assert "Data Analysis" in resultat3


# Test 4 : Profil Développement Python
resultat4 = proposer_domaines([
    "python",
    "fastapi",
    "api rest"
])

assert "Développement Python" in resultat4


print("Test 1 :", resultat1)
print("Test 2 :", resultat2)
print("Test 3 :", resultat3)
print("Test 4 :", resultat4)

print("\nTous les tests sont réussis !")
