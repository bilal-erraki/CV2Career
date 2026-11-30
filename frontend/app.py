
import streamlit as st
import requests


API_URL = "http://127.0.0.1:8000"


# 1. Configuration de la page
st.set_page_config(
    page_title="CV2Career",
    page_icon="📄",
    layout="wide"
)


st.markdown("""
<style>

    /* Organisation des onglets */
    .stTabs [role="tablist"] {
        display: flex !important;
        gap: 20px !important;
        padding: 10px 0 !important;
        border: none !important;
    }

    /* Cadre de chaque onglet */
    .stTabs [role="tab"] {
        flex: 1 !important;
        height: 65px !important;
        padding: 15px 25px !important;
        border: 2px solid #555555 !important;
        border-radius: 12px !important;
        background-color: #262421 !important;
        justify-content: center !important;
        cursor: pointer;
        transition: all 0.2s ease;
    }

    /* Taille du texte */
    .stTabs [role="tab"],
    .stTabs [role="tab"] p,
    .stTabs [role="tab"] span {
        font-size: 22px !important;
        font-weight: 600 !important;
    }

    /* Effet au survol */
    .stTabs [role="tab"]:hover {
        border-color: #ff4b4b !important;
        background-color: #332326 !important;
    }

    /* Onglet selectionne */
    .stTabs [role="tab"][aria-selected="true"] {
        border-color: #ff4b4b !important;
        background-color: #392023 !important;
        color: #ff4b4b !important;
    }

    /* Supprimer les anciennes lignes */
    .stTabs [role="tablist"]::after,
    .stTabs .react-aria-SelectionIndicator,
    .stTabs [data-baseweb="tab-highlight"],
    .stTabs [data-baseweb="tab-border"] {
        display: none !important;
    }

</style>
""", unsafe_allow_html=True)


if "resultat_analyse" not in st.session_state:
    st.session_state["resultat_analyse"] = None

def afficher_matching(matching: dict):
    """Afficher les resultats du matching."""

    st.divider()

    st.header("Résultats du matching")

    st.write(f"**Poste :** {matching['titre_offre']}")

    # 1. Recuperer les scores
    score_obligatoire = matching["score_obligatoire"]
    score_souhaite = matching["score_souhaite"]

    # 2. Afficher les scores
    col1, col2 = st.columns(2)

    with col1:

        if score_obligatoire is not None:

            st.metric(
                "Compétences obligatoires",
                f"{score_obligatoire:.2f} %"
            )

            st.progress(score_obligatoire / 100)

        else:

            st.metric(
                "Compétences obligatoires",
                "Non applicable"
            )

    with col2:

        if score_souhaite is not None:

            st.metric(
                "Compétences souhaitées",
                f"{score_souhaite:.2f} %"
            )

            st.progress(score_souhaite / 100)

        else:

            st.metric(
                "Compétences souhaitées",
                "Non applicable"
            )

    st.caption(
        "Les scores représentent la couverture des "
        "compétences de l'offre déclarées dans le CV, "
        "et non une probabilité de recrutement."
    )

    # 3. Afficher les competences obligatoires
    st.subheader("Compétences obligatoires")

    col1, col2 = st.columns(2)

    with col1:

        st.markdown("**Compétences correspondantes**")

        competences = matching[
            "competences_obligatoires_correspondantes"
        ]

        if competences:

            for competence in competences:
                st.success(competence)

        else:
            st.info("Aucune compétence correspondante.")

    with col2:

        st.markdown("**Compétences non déclarées**")

        competences = matching[
            "competences_obligatoires_manquantes"
        ]

        if competences:

            for competence in competences:
                st.warning(competence)

        else:
            st.info("Aucune compétence non déclarée.")

    # 4. Afficher les competences souhaitees
    st.subheader("Compétences souhaitées")

    col1, col2 = st.columns(2)

    with col1:

        st.markdown("**Compétences correspondantes**")

        competences = matching[
            "competences_souhaitees_correspondantes"
        ]

        if competences:

            for competence in competences:
                st.success(competence)

        else:
            st.info("Aucune compétence correspondante.")

    with col2:

        st.markdown("**Compétences non déclarées**")

        competences = matching[
            "competences_souhaitees_manquantes"
        ]

        if competences:

            for competence in competences:
                st.warning(competence)

        else:
            st.info("Aucune compétence non déclarée.")


def afficher_questions_entretien(resultat: dict):
    """Afficher les questions d'entretien."""

    st.divider()

    st.header("Questions d'entretien")

    # 1. Recuperer les informations
    questions = resultat["questions"]

    methode = resultat["methode_questions"]

    fallback = resultat["fallback_utilise"]

    # 2. Afficher la methode utilisee
    if methode == "gemini":

        st.success(
            f"{len(questions)} questions générées par Gemini."
        )

    elif fallback:

        st.warning(
            "Gemini est temporairement indisponible "
            "ou sa réponse n'est pas exploitable. "
            "Les questions ont été générées "
            "par notre méthode classique."
        )

    else:

        st.info(
            f"{len(questions)} questions générées "
            "par la méthode classique."
        )

    # 3. Verifier la presence de questions
    if not questions:

        st.info("Aucune question disponible.")

        return

    # 4. Definir les labels
    labels_types = {
        "validation": "Validation",
        "exploration": "Exploration"
    }

    labels_sources = {
        "projet": "Projet",
        "experience": "Expérience professionnelle",
        "generique": "Générique"
    }

    # 5. Afficher chaque question
    for numero, question in enumerate(
        questions,
        start=1
    ):

        competence = question["competence"]

        type_question = labels_types.get(
            question["type"],
            question["type"]
        )

        source = labels_sources.get(
            question.get("source", "generique"),
            "Générique"
        )

        with st.container(border=True):

            st.markdown(
                f"#### Question {numero} — {competence}"
            )

            st.caption(
                f"Type : {type_question} | "
                f"Source : {source}"
            )

            st.write(question["question"])


def afficher_profil_candidat(profil: dict):
    """Afficher les informations extraites du CV."""

    st.divider()

    st.header("Profil du candidat")

    # 1. Recuperer les informations
    competences = profil.get("competences", [])
    domaines = profil.get("domaines_probables", [])
    formations = profil.get("formations", [])
    experiences = profil.get("experiences", [])
    projets = profil.get("projets", [])

    # 2. Afficher les indicateurs
    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Compétences", len(competences))
    col2.metric("Formations", len(formations))
    col3.metric("Expériences", len(experiences))
    col4.metric("Projets", len(projets))

    # 3. Afficher les domaines probables
    st.subheader("Domaines professionnels probables")

    if domaines:
        for domaine in domaines:
            st.info(domaine)
    else:
        st.info("Aucun domaine identifié.")

    # 4. Afficher les competences
    with st.expander("Compétences déclarées"):

        if competences:
            st.write(", ".join(competences))
        else:
            st.info("Aucune compétence détectée.")

    # 5. Afficher les formations
    st.subheader("Formations")

    if not formations:
        st.info("Aucune formation détectée.")

    for formation in formations:

        with st.container(border=True):

            st.markdown(
                f"**{formation.get('intitule', 'Formation')}**"
            )

            st.caption(
                formation.get("periode") or "Période non précisée"
            )

    # 6. Afficher les experiences
    st.subheader("Expériences professionnelles")

    if not experiences:
        st.info("Aucune expérience détectée.")

    for experience in experiences:

        with st.container(border=True):

            st.markdown(
                f"**{experience.get('entreprise', 'Entreprise')}**"
            )

            st.write(experience.get("poste", ""))

            st.caption(
                experience.get("periode") or "Période non précisée"
            )

            for mission in experience.get("missions", []):
                st.write(f"- {mission}")

    # 7. Afficher les projets
    st.subheader("Projets")

    if not projets:
        st.info("Aucun projet détecté.")

    for projet in projets:

        with st.container(border=True):

            st.markdown(
                f"**{projet.get('nom', 'Projet')}**"
            )

            if projet.get("annee"):
                st.caption(str(projet["annee"]))

            technologies = projet.get("technologies", [])

            if technologies:

                st.markdown("**Technologies utilisées**")

                st.write(", ".join(technologies))

            for realisation in projet.get("realisations", []):
                st.write(f"- {realisation}")


# 2. En-tête
st.title("CV2Career")
st.subheader("Assistant intelligent de recrutement")

st.write(
    "Analysez les CV, comparez les compétences "
    "avec une offre d'emploi et préparez "
    "des entretiens personnalisés."
)

with st.expander("Confidentialité et utilisation des données"):

    st.markdown(
        """
        - L'extraction du CV et le matching sont réalisés localement.
        - Certaines informations professionnelles extraites du CV
          et de l'offre sont transmises à Gemini pour générer
          les questions d'entretien.
        - Le fichier PDF original n'est pas envoyé directement à Gemini.
        - Utilisez uniquement des CV que vous êtes autorisé à traiter.
        - Les résultats constituent une aide au recrutement
          et ne remplacent pas une décision humaine.
        """
    )

st.divider()


# 3. Formulaire principal
with st.form("formulaire_analyse"):

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("CV du candidat")

        fichier_cv = st.file_uploader(
            "Importer un CV au format PDF",
            type=["pdf"]
        )

    with col2:
        st.subheader("Offre d'emploi")

        texte_offre = st.text_area(
            "Collez le texte de l'offre",
            height=250,
            max_chars=20_000,
            placeholder=(
                "Data Scientist Junior\n\n"
                "Description du poste...\n\n"
                "Compétences obligatoires\n"
                "Python, SQL, Machine Learning"
            )
        )

    mode_questions = "gemini"

    confirmation_confidentialite = st.checkbox(
        "Je confirme être autorisé à traiter ce CV et avoir "
        "pris connaissance de l'utilisation de Gemini.",
        value=False
    )

    bouton_analyser = st.form_submit_button(
        "Analyser le candidat",
        type="primary",
        use_container_width=True
    )



# 4. Traiter le formulaire
if bouton_analyser:

    st.session_state["resultat_analyse"] = None

    if not confirmation_confidentialite:

        st.warning(
            "Veuillez confirmer avoir pris connaissance "
            "des conditions de traitement des données."
        )

    elif fichier_cv is None:

        st.warning("Veuillez importer un CV PDF.")

    elif fichier_cv.size > 5 * 1024 * 1024:

        st.warning("Le CV ne doit pas dépasser 5 Mo.")

    elif len(texte_offre.strip().splitlines()) < 2:

        st.warning(
            "Veuillez saisir une offre contenant "
            "un titre et une description."
        )

    else:

        with st.spinner("Analyse du candidat en cours..."):

            try:

                reponse = requests.post(
                    f"{API_URL}/entretien/pdf",

                    files={
                        "file": (
                            fichier_cv.name,
                            fichier_cv.getvalue(),
                            "application/pdf"
                        )
                    },

                    data={
                        "texte_offre": texte_offre,
                        "mode_questions": "gemini"
                    },

                    timeout=120
                )
                
                if reponse.status_code == 200:

                    st.session_state["resultat_analyse"] = reponse.json()

                else:

                    messages_erreurs = {
                        400: "Le CV ou l'offre d'emploi est invalide.",
                        413: "Le fichier ou la requete est trop volumineux.",
                        422: "Les donnees envoyees sont invalides.",
                        429: "Trop de requetes. Veuillez reessayer.",
                        500: "Une erreur interne est survenue.",
                        503: "Le service est temporairement indisponible."
                    }

                    message = messages_erreurs.get(
                        reponse.status_code,
                        "Une erreur est survenue pendant l'analyse."
                    )

                    st.error(message)

            except requests.exceptions.ConnectionError:

                st.error(
                    "Impossible de se connecter au backend. "
                    "Vérifiez que FastAPI est démarré."
                )

            except requests.exceptions.Timeout:

                st.error(
                    "Le serveur met trop de temps à répondre."
                )

            except requests.exceptions.RequestException:

                st.error(
                    "Une erreur de communication est survenue."
                )


# 5. Afficher les resultats de l'analyse

if st.session_state["resultat_analyse"] is not None:

    if st.button("Effacer les résultats de l'analyse"):

        st.session_state["resultat_analyse"] = None

        st.rerun()

    resultat = st.session_state["resultat_analyse"]

    st.success("Analyse terminée avec succès.")

    onglet_profil, onglet_matching, onglet_entretien = st.tabs([
        "Profil candidat",
        "Matching candidat-offre",
        "Questions d'entretien"
    ])

    with onglet_profil:

        afficher_profil_candidat(
            resultat["profil_candidat"]
        )

    with onglet_matching:

        afficher_matching(
            resultat["matching"]
        )

    with onglet_entretien:

        afficher_questions_entretien(resultat)
