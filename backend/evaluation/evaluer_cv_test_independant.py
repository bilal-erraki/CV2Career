
import json
import unicodedata

from pathlib import Path
from collections import Counter

from backend.app.services.pdf_extractor import (
    extraire_texte_pdf,
    extraire_liens_pdf
)

from backend.app.services.cv_analyzer import (
    construire_profil_candidat
)


# 1. Definir les chemins

RACINE = Path(__file__).resolve().parents[2]

DOSSIER_TEST = (
    RACINE / "data" / "evaluation" / "test_independant"
)

DOSSIER_CV = DOSSIER_TEST / "cv"


# 2. Charger les annotations

with (DOSSIER_TEST / "annotations.json").open(
    "r",
    encoding="utf-8"
) as fichier:

    annotations = json.load(fichier)


# 3. Normaliser les textes

def normaliser(texte):

    if texte is None:
        return ""

    texte = unicodedata.normalize("NFC", str(texte))

    texte = texte.casefold().strip()

    texte = texte.replace("–", "-")
    texte = texte.replace("—", "-")

    return " ".join(texte.split())


def normaliser_liste(valeurs):

    return tuple(sorted(
        normaliser(valeur)
        for valeur in valeurs
    ))


def normaliser_puces(valeurs):

    return tuple(sorted(
        normaliser(valeur).lstrip("-•* ").strip()
        for valeur in valeurs
    ))


# 4. Representer les formations

def representer_formation(formation):

    return (
        normaliser(formation.get("intitule")),
        normaliser(formation.get("periode"))
    )


# 5. Representer les experiences

def representer_experience(
    experience,
    avec_missions=False
):

    resultat = (
        normaliser(experience.get("entreprise")),
        normaliser(experience.get("poste")),
        normaliser(experience.get("periode"))
    )

    if avec_missions:

        missions = normaliser_puces(
            experience.get("missions", [])
        )

        resultat += (missions,)

    return resultat


# 6. Representer les projets

def representer_projet(
    projet,
    avec_realisations=False,
    avec_technologies=False
):

    resultat = (
        normaliser(projet.get("nom")),
        normaliser(projet.get("annee"))
    )

    if avec_realisations:

        realisations = normaliser_puces(
            projet.get("realisations", [])
        )

        resultat += (realisations,)

    if avec_technologies:

        technologies = normaliser_liste(
            projet.get("technologies", [])
        )

        resultat += (technologies,)

    return resultat


# 7. Construire les representations a comparer

def representer_profil(profil):

    return {

        "competences": [
            normaliser(competence)
            for competence in profil["competences"]
        ],

        "formations": [
            representer_formation(formation)
            for formation in profil["formations"]
        ],

        "experiences_identification": [
            representer_experience(experience)
            for experience in profil["experiences"]
        ],

        "experiences_avec_missions": [
            representer_experience(
                experience,
                avec_missions=True
            )
            for experience in profil["experiences"]
        ],

        "projets_identification": [
            representer_projet(projet)
            for projet in profil["projets"]
        ],

        "projets_avec_realisations": [
            representer_projet(
                projet,
                avec_realisations=True
            )
            for projet in profil["projets"]
        ],

        "projets_avec_technologies": [
            representer_projet(
                projet,
                avec_technologies=True
            )
            for projet in profil["projets"]
        ]
    }


# 8. Comparer les annotations et les predictions

def comparer(attendus, extraits):

    attendus = Counter(attendus)

    extraits = Counter(extraits)

    vrais_positifs = attendus & extraits

    faux_positifs = extraits - attendus

    faux_negatifs = attendus - extraits

    return {
        "tp": sum(vrais_positifs.values()),
        "fp": sum(faux_positifs.values()),
        "fn": sum(faux_negatifs.values()),
        "faux_positifs": list(faux_positifs.elements()),
        "faux_negatifs": list(faux_negatifs.elements())
    }


# 9. Calculer les metriques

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


# 10. Initialiser les compteurs

categories = [
    "competences",
    "formations",
    "experiences_identification",
    "experiences_avec_missions",
    "projets_identification",
    "projets_avec_realisations",
    "projets_avec_technologies"
]

compteurs = {
    categorie: {
        "tp": 0,
        "fp": 0,
        "fn": 0,
        "cv_exacts": 0
    }
    for categorie in categories
}

nombre_profils_exacts = 0


# 11. Evaluer chaque CV

for annotation in annotations:

    nom_fichier = annotation["fichier"]

    chemin_pdf = DOSSIER_CV / nom_fichier

    contenu_pdf = chemin_pdf.read_bytes()

    texte, _, _, _ = extraire_texte_pdf(contenu_pdf)

    liens_pdf = extraire_liens_pdf(contenu_pdf)

    profil = construire_profil_candidat(
        texte,
        liens_pdf
    )

    # Transformer les annotations et les predictions

    reference = representer_profil(annotation)

    prediction = representer_profil(profil)

    profil_exact = True

    print("\n" + "=" * 70)

    print("CV :", nom_fichier)


    # Evaluer chaque categorie

    for categorie in categories:

        resultat = comparer(
            reference[categorie],
            prediction[categorie]
        )

        tp = resultat["tp"]
        fp = resultat["fp"]
        fn = resultat["fn"]

        compteurs[categorie]["tp"] += tp
        compteurs[categorie]["fp"] += fp
        compteurs[categorie]["fn"] += fn

        if fp == 0 and fn == 0:

            compteurs[categorie]["cv_exacts"] += 1

        else:

            profil_exact = False

        print(f"\n--- {categorie.upper()} ---")

        print("TP :", tp, "| FP :", fp, "| FN :", fn)

        if fp > 0:
            print(
                "Faux positifs :",
                resultat["faux_positifs"]
            )

        if fn > 0:
            print(
                "Faux negatifs :",
                resultat["faux_negatifs"]
            )

    if profil_exact:

        nombre_profils_exacts += 1

        print("\nProfil entierement correct : Oui")

    else:

        print("\nProfil entierement correct : Non")


# 12. Afficher les resultats globaux

nombre_cv = len(annotations)

print("\n" + "=" * 70)

print("=== EVALUATION DU DATASET INDEPENDANT ===")

print("Nombre de CV :", nombre_cv)


for categorie, valeurs in compteurs.items():

    precision, rappel, f1 = calculer_metriques(
        valeurs["tp"],
        valeurs["fp"],
        valeurs["fn"]
    )

    print(f"\n--- {categorie.upper()} ---")

    print("Total TP :", valeurs["tp"])
    print("Total FP :", valeurs["fp"])
    print("Total FN :", valeurs["fn"])

    print(f"Precision : {precision:.4f}")
    print(f"Rappel : {rappel:.4f}")
    print(f"F1-score : {f1:.4f}")

    taux_exact = (
        valeurs["cv_exacts"] / nombre_cv * 100
    )

    print(
        f"CV parfaitement extraits : "
        f"{valeurs['cv_exacts']}/{nombre_cv}"
    )

    print(
        f"Correspondance exacte : "
        f"{taux_exact:.2f} %"
    )


# 13. Afficher la correspondance globale

print("\n" + "=" * 70)

print("=== BILAN GLOBAL ===")

print(
    f"Profils entierement corrects : "
    f"{nombre_profils_exacts}/{nombre_cv}"
)

print(
    f"Taux global de correspondance exacte : "
    f"{nombre_profils_exacts / nombre_cv * 100:.2f} %"
)

print("\nEvaluation terminee !")
