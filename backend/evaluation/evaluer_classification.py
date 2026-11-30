
from backend.app.services.cv_parser import proposer_domaines


IA = "Intelligence Artificielle / Data Science"
DATA = "Data Analysis"
DEV = "Développement Python"


# Profils fictifs avec domaines attendus
profils = [
    {
        "nom": "Python seul",
        "competences": ["python"],
        "attendus": []
    },
    {
        "nom": "Profil IA",
        "competences": [
            "python", "machine learning", "scikit-learn"
        ],
        "attendus": [IA]
    },
    {
        "nom": "Data Analyst",
        "competences": ["sql", "pandas", "excel"],
        "attendus": [DATA]
    },
    {
        "nom": "Developpeur Backend",
        "competences": ["python", "fastapi", "api rest"],
        "attendus": [DEV]
    },
    {
        "nom": "IA et Data Analysis",
        "competences": [
            "python", "machine learning", "pandas", "sql"
        ],
        "attendus": [IA, DATA]
    },
    {
        "nom": "Profil multidomaine",
        "competences": [
            "python", "machine learning",
            "pandas", "sql", "fastapi"
        ],
        "attendus": [IA, DATA, DEV]
    },
    {
        "nom": "Data Science sans bibliotheque ML",
        "competences": [
            "python", "feature engineering", "data science"
        ],
        "attendus": [IA]
    },
    {
        "nom": "Outils generaux",
        "competences": ["git", "docker"],
        "attendus": []
    },
    {
        "nom": "Deep Learning",
        "competences": ["pytorch", "tensorflow"],
        "attendus": [IA]
    }
]


# Evaluer la classification
corrects = 0

for profil in profils:

    prediction = proposer_domaines(
        profil["competences"]
    )

    attendus = profil["attendus"]

    # Comparer les ensembles de domaines
    est_correct = set(prediction) == set(attendus)

    if est_correct:
        corrects += 1

    print("\nProfil :", profil["nom"])
    print("Attendus :", attendus)
    print("Predits  :", prediction)
    print("Resultat :", "OK" if est_correct else "ERREUR")


# Calculer la concordance exacte
total = len(profils)
taux = corrects / total

print("\n=== BILAN ===")
print("Profils :", total)
print("Predictions exactes :", corrects)
print(f"Taux de concordance : {taux:.2%}")
