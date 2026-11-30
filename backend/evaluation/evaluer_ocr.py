
import json
import time
import unicodedata

from pathlib import Path

from backend.app.services.pdf_extractor import (
    extraire_texte_pdf,
    extraire_liens_pdf
)

from backend.app.services.cv_analyzer import (
    construire_profil_candidat
)


# 1. Definir les chemins
RACINE = Path(__file__).resolve().parents[2]

DOSSIER_EVALUATION = RACINE / "data" / "evaluation"

DOSSIER_CV = DOSSIER_EVALUATION / "cv"

DOSSIER_SCANNES = DOSSIER_EVALUATION / "cv_scannes"


# 2. Charger les annotations
with (DOSSIER_EVALUATION / "annotations.json").open(
    "r",
    encoding="utf-8"
) as fichier:

    annotations = json.load(fichier)


# 3. Normaliser le texte
def normaliser_texte(texte):

    texte = unicodedata.normalize("NFC", texte)

    return texte.casefold().split()


# 4. Calculer la distance de Levenshtein
def distance_levenshtein(reference, prediction):

    n = len(reference)
    m = len(prediction)

    matrice = [
        [0] * (m + 1)
        for _ in range(n + 1)
    ]

    for i in range(n + 1):
        matrice[i][0] = i

    for j in range(m + 1):
        matrice[0][j] = j

    for i in range(1, n + 1):

        for j in range(1, m + 1):

            cout = (
                0 if reference[i - 1] == prediction[j - 1]
                else 1
            )

            matrice[i][j] = min(
                matrice[i - 1][j] + 1,
                matrice[i][j - 1] + 1,
                matrice[i - 1][j - 1] + cout
            )

    return matrice[n][m]


# 5. Analyser un CV avec notre pipeline
def analyser_cv(chemin_pdf):

    contenu_pdf = chemin_pdf.read_bytes()

    debut = time.perf_counter()

    texte, nombre_pages, pages_ocr, pages_sans_texte = (
        extraire_texte_pdf(contenu_pdf)
    )

    liens_pdf = extraire_liens_pdf(contenu_pdf)

    profil = construire_profil_candidat(
        texte,
        liens_pdf
    )

    duree = time.perf_counter() - debut

    return {
        "texte": texte,
        "profil": profil,
        "nombre_pages": nombre_pages,
        "pages_ocr": pages_ocr,
        "pages_sans_texte": pages_sans_texte,
        "duree": duree
    }


# 6. Calculer les erreurs de competences
def comparer_competences(attendues, extraites):

    attendues = set(attendues)
    extraites = set(extraites)

    tp = attendues & extraites
    fp = extraites - attendues
    fn = attendues - extraites

    return tp, fp, fn


# 7. Calculer les metriques
def calculer_metriques(tp, fp, fn):

    precision = tp / (tp + fp) if tp + fp else 0.0

    rappel = tp / (tp + fn) if tp + fn else 0.0

    f1 = (
        2 * precision * rappel / (precision + rappel)
        if precision + rappel
        else 0.0
    )

    return precision, rappel, f1


# 8. Initialiser les compteurs
total_erreurs = 0
total_mots = 0

nombre_cv_ocr = 0

temps_numerique = 0.0
temps_ocr = 0.0

compteurs = {
    "numerique": {"tp": 0, "fp": 0, "fn": 0},
    "ocr": {"tp": 0, "fp": 0, "fn": 0}
}

champs = [
    "competences",
    "formations",
    "experiences",
    "projets"
]

correspondances = {
    champ: 0 for champ in champs
}


# 9. Evaluer chaque paire de CV
for annotation in annotations:

    nom_fichier = annotation["fichier"]

    # Analyser le PDF numerique
    numerique = analyser_cv(
        DOSSIER_CV / nom_fichier
    )

    # Analyser le PDF scanne
    scanne = analyser_cv(
        DOSSIER_SCANNES / nom_fichier
    )

    # Verifier l'activation de l'OCR
    if scanne["pages_ocr"]:
        nombre_cv_ocr += 1

    # Comparer les textes
    reference = normaliser_texte(
        numerique["texte"]
    )

    prediction = normaliser_texte(
        scanne["texte"]
    )

    erreurs = distance_levenshtein(
        reference,
        prediction
    )

    wer = (
        erreurs / len(reference)
        if reference
        else None
    )

    total_erreurs += erreurs
    total_mots += len(reference)

    # Cumuler les temps
    temps_numerique += numerique["duree"]
    temps_ocr += scanne["duree"]

    # Afficher les informations OCR
    print("\n" + "=" * 60)

    print("CV :", nom_fichier)

    print("Pages OCR numerique :", numerique["pages_ocr"])
    print("Pages OCR scanne :", scanne["pages_ocr"])

    print("Pages sans texte :", scanne["pages_sans_texte"])

    print("Mots de reference :", len(reference))
    print("Mots reconnus :", len(prediction))
    print("Nombre d'erreurs :", erreurs)

    if wer is not None:
        print(f"WER : {wer * 100:.2f} %")
    else:
        print("WER : non applicable")

    # Evaluer les competences des deux versions
    attendues = annotation["competences_attendues"]

    for mode, resultat in [
        ("numerique", numerique),
        ("ocr", scanne)
    ]:

        extraites = resultat["profil"]["competences"]

        tp, fp, fn = comparer_competences(
            attendues,
            extraites
        )

        compteurs[mode]["tp"] += len(tp)
        compteurs[mode]["fp"] += len(fp)
        compteurs[mode]["fn"] += len(fn)

        print(f"\n--- Competences : {mode} ---")

        print("Attendues :", sorted(attendues))
        print("Extraites :", sorted(extraites))
        print("Faux positifs :", sorted(fp))
        print("Faux negatifs :", sorted(fn))

    # Comparer les profils numerique et OCR
    print("\n--- Comparaison des profils ---")

    for champ in champs:

        valeur_numerique = numerique["profil"][champ]

        valeur_ocr = scanne["profil"][champ]

        identique = valeur_numerique == valeur_ocr

        if identique:

            correspondances[champ] += 1

            print(champ, ": Identique")

        else:

            print(champ, ": Different")
            print("Numerique :", valeur_numerique)
            print("OCR :", valeur_ocr)

    # Afficher les temps
    print(
        f"\nTemps numerique : "
        f"{numerique['duree']:.4f} s"
    )

    print(
        f"Temps OCR : "
        f"{scanne['duree']:.4f} s"
    )


# 10. Calculer le WER global
nombre_cv = len(annotations)

wer_global = (
    total_erreurs / total_mots
    if total_mots
    else None
)


# 11. Afficher le bilan global
print("\n" + "=" * 60)

print("=== EVALUATION GLOBALE OCR ===")

print("Nombre de CV :", nombre_cv)

print(
    f"Activation OCR : "
    f"{nombre_cv_ocr}/{nombre_cv}"
)

print("Total mots de reference :", total_mots)

print("Total erreurs OCR :", total_erreurs)

if wer_global is not None:
    print(f"WER global : {wer_global * 100:.2f} %")


# 12. Afficher les metriques des competences
for mode, valeurs in compteurs.items():

    precision, rappel, f1 = calculer_metriques(
        valeurs["tp"],
        valeurs["fp"],
        valeurs["fn"]
    )

    print(f"\n--- Competences : {mode} ---")

    print("Total TP :", valeurs["tp"])
    print("Total FP :", valeurs["fp"])
    print("Total FN :", valeurs["fn"])

    print(f"Precision : {precision:.4f}")
    print(f"Rappel : {rappel:.4f}")
    print(f"F1-score : {f1:.4f}")


# 13. Afficher la correspondance des profils
print("\n--- Correspondance des profils ---")

for champ, nombre in correspondances.items():

    print(
        f"{champ} : "
        f"{nombre}/{nombre_cv} "
        f"({nombre / nombre_cv * 100:.2f} %)"
    )


# 14. Afficher les temps moyens
print("\n--- Temps de traitement ---")

print(
    f"Temps moyen numerique : "
    f"{temps_numerique / nombre_cv:.4f} s"
)

print(
    f"Temps moyen OCR : "
    f"{temps_ocr / nombre_cv:.4f} s"
)

if temps_numerique > 0:

    print(
        f"Facteur de ralentissement : "
        f"{temps_ocr / temps_numerique:.2f}x"
    )

print("\nEvaluation OCR terminee !")
