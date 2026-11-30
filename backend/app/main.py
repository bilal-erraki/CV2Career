
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from backend.app.schemas import ReponseAnalyseCV
from backend.app.schemas import RequeteMatching
import logging
import time

from backend.app.services.questions_llm import (
    generer_questions_llm
)

from backend.app.services.questions_entretien import (
    generer_questions_entretien,
    personnaliser_questions_projets,
    personnaliser_questions_experiences
)
from backend.app.schemas import RequeteMatchingTexte

from backend.app.services.offre_parser import (
    construire_offre_depuis_texte
)

from backend.app.services.matching import (
    comparer_candidat_offre
)

from backend.app.services.pdf_extractor import (
    extraire_texte_pdf,
    extraire_liens_pdf,
)
from backend.app.services.cv_analyzer import (
    construire_profil_candidat,
)


app = FastAPI(title="CV2Career API")

# Configuration de la journalisation
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s"
)

logger = logging.getLogger("cv2career")

MAX_FILE_SIZE = 5 * 1024 * 1024  # 5 Mo
MAX_OFFRE_LENGTH = 20_000

def verifier_texte_offre(texte_offre: str) -> None:
    """Verifier la validite du texte de l'offre."""

    if not texte_offre.strip():
        raise HTTPException(
            status_code=400,
            detail="Le texte de l'offre est vide."
        )

    if len(texte_offre) > MAX_OFFRE_LENGTH:
        raise HTTPException(
            status_code=400,
            detail=(
                f"L'offre ne doit pas dépasser "
                f"{MAX_OFFRE_LENGTH} caractères."
            )
        )

# 1. Route d'accueil
@app.get("/")
def accueil():
    return {
        "message": "Bienvenue dans CV2Career",
        "description": "Plateforme intelligente de recrutement",
    }


# 2. Verification du serveur
@app.get("/health")
def verifier_etat():
    return {"status": "ok"}


# 3. Importation et analyse d'un CV
async def analyser_fichier_pdf(file: UploadFile) -> dict:

    # Verifier l'extension du fichier
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Seuls les fichiers PDF sont acceptés.",
        )

    # Lire le contenu avec une limite de taille
    contenu = await file.read(MAX_FILE_SIZE + 1)

    if len(contenu) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="Le fichier dépasse 5 Mo.",
        )

    # Verifier la signature PDF
    if not contenu.startswith(b"%PDF-"):
        raise HTTPException(
            status_code=400,
            detail="Le fichier ne semble pas être un PDF valide.",
        )

    # Extraire le texte et les liens
    try:
        texte, nombre_pages, pages_ocr, pages_sans_texte = (
            extraire_texte_pdf(contenu)
        )

        liens_pdf = extraire_liens_pdf(contenu)

    except ValueError as erreur:
        raise HTTPException(
            status_code=400,
            detail=str(erreur),
        ) from erreur

    # Construire le profil candidat complet
    profil = construire_profil_candidat(
        texte,
        liens_pdf,
    )

    # Retourner le resultat au format JSON
    return {
        "filename": file.filename,
        "size_bytes": len(contenu),
        "nombre_pages": nombre_pages,
        "nombre_caracteres": len(texte),
        "nombre_liens_pdf": len(liens_pdf),
        "pages_ocr": pages_ocr,
        "pages_sans_texte": pages_sans_texte,
        "ocr_utilise": bool(pages_ocr),
        "profil_candidat": profil,
        "message": "Analyse du CV terminée.",
    }


@app.post("/cv/upload", response_model=ReponseAnalyseCV)
async def importer_cv(file: UploadFile = File(...)):

    return await analyser_fichier_pdf(file)


@app.post("/matching/competences")
def effectuer_matching(requete: RequeteMatching):

    resultat = comparer_candidat_offre(
        requete.competences_candidat,
        requete.offre
    )

    return resultat


@app.post("/matching/texte")
def effectuer_matching_texte(requete: RequeteMatchingTexte):

    verifier_texte_offre(requete.texte_offre)

    # 1. Construire l'offre à partir du texte
    try:
        offre = construire_offre_depuis_texte(
            requete.texte_offre
        )

    except ValueError as erreur:
        raise HTTPException(
            status_code=400,
            detail=str(erreur)
        ) from erreur

    # 2. Comparer le candidat à l'offre
    resultat = comparer_candidat_offre(
        requete.competences_candidat,
        offre
    )

    # 3. Retourner le résultat
    return resultat


@app.post("/matching/pdf")
async def effectuer_matching_pdf(
    file: UploadFile = File(...),
    texte_offre: str = Form(...)
):

    verifier_texte_offre(texte_offre)

    # 1. Analyser le fichier PDF
    analyse_cv = await analyser_fichier_pdf(file)

    # 2. Récupérer les compétences du candidat
    competences_candidat = analyse_cv[
        "profil_candidat"
    ]["competences"]

    # 3. Construire l'offre depuis son texte
    try:
        offre = construire_offre_depuis_texte(
            texte_offre
        )

    except ValueError as erreur:
        raise HTTPException(
            status_code=400,
            detail=str(erreur)
        ) from erreur

    # 4. Comparer le candidat avec l'offre
    resultat = comparer_candidat_offre(
        competences_candidat,
        offre
    )

    # 5. Retourner le résultat
    return resultat



@app.post("/entretien/pdf")
async def preparer_entretien_pdf(
    file: UploadFile = File(...),
    texte_offre: str = Form(...),
    mode_questions: str = Form("gemini")
):

    verifier_texte_offre(texte_offre)

    # 1. Analyser le CV PDF
    analyse_cv = await analyser_fichier_pdf(file)

    profil = analyse_cv["profil_candidat"]

    # 2. Construire l'offre d'emploi
    try:

        offre = construire_offre_depuis_texte(
            texte_offre
        )

    except ValueError as erreur:

        raise HTTPException(
            status_code=400,
            detail=str(erreur)
        ) from erreur

    # 3. Calculer le matching
    matching = comparer_candidat_offre(
        profil["competences"],
        offre
    )

    # 4. Verifier le mode demande
    if mode_questions not in ("classique", "gemini"):

        raise HTTPException(
            status_code=400,
            detail="Mode invalide : utilisez classique ou gemini."
        )

    # 5. Initialiser les parametres
    methode_utilisee = "classique"

    fallback_utilise = False

    nombre_questions_max = 4

    # 6. Generer les questions avec Gemini
    if mode_questions == "gemini":

        debut = time.perf_counter()

        try:

            logger.info("Generation des questions avec Gemini.")

            questions = generer_questions_llm(
                profil,
                offre,
                matching,
                nombre_questions=nombre_questions_max
            )

            methode_utilisee = "gemini"

            logger.info("Generation Gemini reussie.")

        except Exception as erreur:

            logger.warning(
                "Echec Gemini (%s). Activation du generateur classique.",
                type(erreur).__name__
            )

            fallback_utilise = True

        finally:

            duree = time.perf_counter() - debut

            logger.info(
                "Duree Gemini : %.2f secondes",
                duree
            )

    # 7. Generation classique ou fallback
    if methode_utilisee == "classique":

        questions = generer_questions_entretien(
            matching,
            nombre_questions=nombre_questions_max
        )

        # Personnaliser uniquement les questions classiques

        questions = personnaliser_questions_projets(
            questions,
            profil
        )

        questions = personnaliser_questions_experiences(
            questions,
            profil
        )

    # 8. Completer la source des questions generiques
    for question in questions:

        question.setdefault(
            "source",
            "generique"
        )

    # 9. Retourner les resultats
    return {
        "titre_offre": offre.titre,
        "profil_candidat": profil,
        "matching": matching,
        "methode_questions": methode_utilisee,
        "fallback_utilise": fallback_utilise,
        "nombre_questions": len(questions),
        "questions": questions
    }
