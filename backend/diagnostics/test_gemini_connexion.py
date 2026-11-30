
from backend.app.services.gemini_client import (
    interroger_gemini
)


# 1. Préparer un prompt simple
prompt = """
Tu es un recruteur spécialisé en Intelligence Artificielle.

Génère une seule question technique en français
pour évaluer les compétences Python
d'un candidat Data Scientist.

Retourne uniquement la question.
"""


# 2. Envoyer le prompt à Gemini
print("\n=== TEST CONNEXION GEMINI ===")

reponse = interroger_gemini(prompt)


# 3. Afficher la réponse
print("\nRéponse de Gemini :")
print(reponse)


# 4. Vérifier la réponse
assert isinstance(reponse, str)
assert len(reponse) > 0


print("\nTest de connexion Gemini réussi !")
