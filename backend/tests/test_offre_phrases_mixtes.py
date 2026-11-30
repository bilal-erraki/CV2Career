
from backend.app.services.offre_parser import (
    extraire_competences_phrases
)


# Test 1 : Obligatoire et souhaite dans une phrase
texte = """
Python est obligatoire, mais Docker serait un plus.
"""

resultat = extraire_competences_phrases(texte)

print("\n=== TEST 1 ===")
print(resultat)

assert resultat["competences_obligatoires"] == [
    "python"
]

assert resultat["competences_souhaitees"] == [
    "docker"
]


# Test 2 : Deux exigences separees par un point-virgule
texte = """
SQL est indispensable ; FastAPI est un atout.
"""

resultat = extraire_competences_phrases(texte)

print("\n=== TEST 2 ===")
print(resultat)

assert resultat["competences_obligatoires"] == [
    "sql"
]

assert resultat["competences_souhaitees"] == [
    "fastapi"
]


print("\nTous les tests des phrases mixtes sont reussis !")
