
from backend.app.services.cv_parser import proposer_domaines


# 1. Definir les domaines

IA = "Intelligence Artificielle / Data Science"
DATA = "Data Analysis"
DEV = "Développement Python"

DOMAINES = [IA, DATA, DEV]


# 2. Definir les nouveaux profils de test

profils = [
    {
        "nom": "Computer Vision",
        "competences": [
            "computer vision", "deep learning",
            "pytorch", "tensorflow"
        ],
        "attendus": [IA]
    },

    {
        "nom": "NLP et LLM",
        "competences": [
            "nlp", "llm", "deep learning"
        ],
        "attendus": [IA]
    },

    {
        "nom": "Analyse de donnees SQL",
        "competences": [
            "sql", "pandas", "postgresql", "excel"
        ],
        "attendus": [DATA]
    },

    {
        "nom": "Analyse de series temporelles",
        "competences": [
            "pandas", "excel", "séries temporelles"
        ],
        "attendus": [DATA]
    },

    {
        "nom": "Developpement API",
        "competences": [
            "python", "fastapi", "api rest", "pytest"
        ],
        "attendus": [DEV]
    },

    {
        "nom": "Developpement Python et Docker",
        "competences": [
            "python", "fastapi", "git", "docker"
        ],
        "attendus": [DEV]
    },

    {
        "nom": "Data Scientist polyvalent",
        "competences": [
            "python", "machine learning",
            "scikit-learn", "sql", "pandas", "excel"
        ],
        "attendus": [IA, DATA]
    },

    {
        "nom": "Developpeur applications IA",
        "competences": [
            "python", "deep learning", "pytorch",
            "fastapi", "api rest"
        ],
        "attendus": [IA, DEV]
    },

    {
        "nom": "Developpeur Data",
        "competences": [
            "python", "sql", "pandas",
            "fastapi", "api rest"
        ],
        "attendus": [DATA, DEV]
    },

    {
        "nom": "Profil multidomaine",
        "competences": [
            "python", "machine learning",
            "scikit-learn", "sql", "pandas",
            "fastapi", "api rest"
        ],
        "attendus": [IA, DATA, DEV]
    },

    {
        "nom": "Outils techniques generaux",
        "competences": [
            "git", "docker", "pytest"
        ],
        "attendus": []
    },

    {
        "nom": "Aucune competence declaree",
        "competences": [],
        "attendus": []
    }
]


# 3. Calculer les metriques

def calculer_metriques(tp, fp, fn):

    precision = (
        tp / (tp + fp)
        if tp + fp
        else 0.0
    )

    rappel = (
        tp / (tp + fn)
        if tp + fn
        else 0.0
    )

    f1 = (
        2 * precision * rappel / (precision + rappel)
        if precision + rappel
        else 0.0
    )

    return precision, rappel, f1


# 4. Initialiser les compteurs par domaine

compteurs = {
    domaine: {
        "tp": 0,
        "fp": 0,
        "fn": 0,
        "tn": 0
    }
    for domaine in DOMAINES
}

profils_exacts = 0

nombre_erreurs = 0


# 5. Evaluer chaque profil

for profil in profils:

    attendus = set(profil["attendus"])

    predits = set(
        proposer_domaines(profil["competences"])
    )

    # Verifier que les domaines predits sont connus

    domaines_inconnus = predits - set(DOMAINES)

    if domaines_inconnus:
        raise ValueError(
            f"Domaines non prevus : {domaines_inconnus}"
        )

    # Comparer les domaines

    tp = attendus & predits

    fp = predits - attendus

    fn = attendus - predits

    nombre_erreurs += len(fp) + len(fn)

    if attendus == predits:
        profils_exacts += 1

    # Mettre a jour les compteurs de chaque domaine

    for domaine in DOMAINES:

        attendu = domaine in attendus

        predit = domaine in predits

        if attendu and predit:

            compteurs[domaine]["tp"] += 1

        elif not attendu and predit:

            compteurs[domaine]["fp"] += 1

        elif attendu and not predit:

            compteurs[domaine]["fn"] += 1

        else:

            compteurs[domaine]["tn"] += 1

    # Afficher les resultats du profil

    print("\n" + "=" * 60)

    print("Profil :", profil["nom"])

    print("Competences :", profil["competences"])

    print("Attendus :", sorted(attendus))

    print("Predits :", sorted(predits))

    print("Vrais positifs :", sorted(tp))

    print("Faux positifs :", sorted(fp))

    print("Faux negatifs :", sorted(fn))

    print(
        "Resultat :",
        "OK" if attendus == predits else "ERREUR"
    )


# 6. Afficher les metriques par domaine

print("\n" + "=" * 60)

print("=== RESULTATS PAR DOMAINE ===")

precisions = []
rappels = []
f1_scores = []

for domaine, valeurs in compteurs.items():

    precision, rappel, f1 = calculer_metriques(
        valeurs["tp"],
        valeurs["fp"],
        valeurs["fn"]
    )

    precisions.append(precision)

    rappels.append(rappel)

    f1_scores.append(f1)

    print("\nDomaine :", domaine)

    print("TP :", valeurs["tp"])
    print("FP :", valeurs["fp"])
    print("FN :", valeurs["fn"])
    print("TN :", valeurs["tn"])

    print(
        "Support :",
        valeurs["tp"] + valeurs["fn"]
    )

    print(f"Precision : {precision:.4f}")
    print(f"Rappel : {rappel:.4f}")
    print(f"F1-score : {f1:.4f}")


# 7. Calculer les micro-metriques

total_tp = sum(
    valeurs["tp"]
    for valeurs in compteurs.values()
)

total_fp = sum(
    valeurs["fp"]
    for valeurs in compteurs.values()
)

total_fn = sum(
    valeurs["fn"]
    for valeurs in compteurs.values()
)

micro_precision, micro_rappel, micro_f1 = (
    calculer_metriques(
        total_tp,
        total_fp,
        total_fn
    )
)


# 8. Calculer les macro-metriques

macro_precision = sum(precisions) / len(DOMAINES)

macro_rappel = sum(rappels) / len(DOMAINES)

macro_f1 = sum(f1_scores) / len(DOMAINES)


# 9. Calculer les metriques multi-label

nombre_profils = len(profils)

exact_match_ratio = (
    profils_exacts / nombre_profils
)

nombre_decisions = (
    nombre_profils * len(DOMAINES)
)

hamming_loss = (
    nombre_erreurs / nombre_decisions
)


# 10. Afficher le bilan global

print("\n" + "=" * 60)

print("=== EVALUATION MULTI-LABEL ===")

print("Nombre de profils :", nombre_profils)

print("Nombre de domaines :", len(DOMAINES))

print("Nombre de decisions :", nombre_decisions)

print("Nombre d'erreurs :", nombre_erreurs)

print("\n--- MICRO-MOYENNE ---")

print("Total TP :", total_tp)
print("Total FP :", total_fp)
print("Total FN :", total_fn)

print(f"Micro Precision : {micro_precision:.4f}")
print(f"Micro Recall : {micro_rappel:.4f}")
print(f"Micro F1-score : {micro_f1:.4f}")


print("\n--- MACRO-MOYENNE ---")

print(f"Macro Precision : {macro_precision:.4f}")
print(f"Macro Recall : {macro_rappel:.4f}")
print(f"Macro F1-score : {macro_f1:.4f}")


print("\n--- METRIQUES MULTI-LABEL ---")

print(
    f"Profils parfaitement classes : "
    f"{profils_exacts}/{nombre_profils}"
)

print(
    f"Exact Match Ratio : "
    f"{exact_match_ratio:.2%}"
)

print(f"Hamming Loss : {hamming_loss:.4f}")

print(f"Hamming Loss (%) : {hamming_loss:.2%}")

print("\nEvaluation terminee !")
