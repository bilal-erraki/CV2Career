
from backend.app.services.cv_parser import extraire_competences


# Test 1 : GitHub ne doit pas impliquer Git
texte1 = "Mon profil GitHub"

resultat1 = extraire_competences(texte1)

print("Test 1 :", resultat1)

assert "git" not in resultat1
assert "github" not in resultat1


# Test 2 : détecter les compétences explicites
texte2 = "Je maîtrise Python, Git et Machine Learning."

resultat2 = extraire_competences(texte2)

print("Test 2 :", resultat2)

assert "python" in resultat2
assert "git" in resultat2
assert "machine learning" in resultat2

print("Tous les tests sont réussis !")
