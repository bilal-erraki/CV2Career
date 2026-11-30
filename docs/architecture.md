
# CV2Career — Architecture et modélisation UML

## 1. Introduction

Ce document présente l'architecture logicielle et la modélisation
de CV2Career à travers différents diagrammes complémentaires.

## 2. Architecture globale

```mermaid
flowchart TD
    U[Recruteur] --> F[Frontend Streamlit]

    subgraph LOCAL["Environnement local"]
        F <-->|HTTP / REST / JSON| A[Backend FastAPI]
        A --> V[Validation Pydantic]

        V --> P[Extraction PDF et OCR]
        P --> C[Analyse du CV]
        C --> D[Classification multi-label]

        V --> O[Analyse de l'offre]
        D --> M[Matching candidat-offre]
        O --> M

        C --> PR[Construction du prompt]
        M --> PR

        PR --> G[Client Gemini]
        G --> Q[Validation des questions]
        Q -->|Réponse valide| R[Résultats]
        Q -->|Réponse invalide| B[Générateur classique]
        G -->|Erreur API| B
        B --> R

        R --> A
    end

    G <-->|HTTPS| L[Google Gemini API]

    classDef frontend fill:#dbeafe,stroke:#2563eb,color:#172554
    classDef backend fill:#dcfce7,stroke:#16a34a,color:#14532d
    classDef external fill:#fef3c7,stroke:#d97706,color:#78350f
    class F frontend
    class A,V backend
    class L external
```

## 3. Diagramme de cas d'utilisation

```mermaid
flowchart LR
    R["👤 Recruteur"]

    subgraph S["Système CV2Career"]
        UC1([Importer un CV PDF])
        UC2([Saisir une offre d'emploi])
        UC3([Confirmer le traitement des données])
        UC4([Analyser un candidat])
        UC5([Consulter le profil candidat])
        UC6([Consulter les domaines professionnels])
        UC7([Consulter les résultats du matching])
        UC8([Consulter les questions d'entretien])
        UC9([Générer les questions])
        UC10([Utiliser le générateur classique])
        UC11([Effacer les résultats])
    end

    G["Service externe Gemini"]

    R --- UC1
    R --- UC2
    R --- UC3
    R --- UC4
    R --- UC5
    R --- UC6
    R --- UC7
    R --- UC8
    R --- UC11

    UC4 -.->|include| UC9
    UC10 -.->|extend : échec Gemini| UC9
    UC9 --- G

    classDef actor fill:#dbeafe,stroke:#2563eb,color:#172554
    classDef usecase fill:#f0fdf4,stroke:#16a34a,color:#14532d
    class R,G actor
    class UC1,UC2,UC3,UC4,UC5,UC6,UC7,UC8,UC9,UC10,UC11 usecase
```

## 4. Diagramme de composants

```mermaid
flowchart TD
    UI["frontend/app.py"]
    API["main.py"]
    SC["schemas.py"]

    UI <-->|REST API| API
    API --> SC

    subgraph EXTRACTION["Extraction documentaire"]
        PDF["pdf_extractor.py"]
        SEC["sections_parser.py"]
        CV["cv_analyzer.py"]
        COMP["cv_parser.py"]
        FOR["formation_parser.py"]
        EXP["experience_parser.py"]
        PRO["project_parser.py"]

        CV --> SEC
        CV --> COMP
        CV --> FOR
        CV --> EXP
        CV --> PRO
    end

    subgraph MATCHING["Analyse et matching"]
        OFF["offre_parser.py"]
        MAT["matching.py"]
    end

    subgraph GENERATION["Génération des questions"]
        QLLM["questions_llm.py"]
        PROMPT["prompt_entretien.py"]
        CLIENT["gemini_client.py"]
        CLASSIC["questions_entretien.py"]

        QLLM --> PROMPT
        QLLM --> CLIENT
        QLLM --> CLASSIC
    end

    API --> PDF
    API --> CV
    API --> OFF
    API --> MAT
    API --> QLLM
    API -->|Mode classique ou fallback| CLASSIC

    OFF --> SC
    PROMPT --> SC
    CLIENT <-->|API externe| GEMINI[Google Gemini]

    classDef api fill:#dbeafe,stroke:#2563eb,color:#172554
    classDef service fill:#dcfce7,stroke:#16a34a,color:#14532d
    classDef llm fill:#fef3c7,stroke:#d97706,color:#78350f
    class UI,API,SC api
    class PDF,SEC,CV,COMP,FOR,EXP,PRO,OFF,MAT service
    class QLLM,PROMPT,CLIENT,CLASSIC,GEMINI llm
```

## 5. Diagramme de classes

```mermaid
classDiagram
    direction TB

    class ModeleCV {
        +ConfigDict model_config
    }

    class Liens {
        +str linkedin
        +str github
    }

    class Identite {
        +str nom
        +str email
        +str telephone
        +Liens liens
    }

    class Formation {
        +str intitule
        +str periode
        +str description
    }

    class Experience {
        +str entreprise
        +str periode
        +str poste
        +str localisation
        +list~str~ details
        +list~str~ missions
    }

    class Projet {
        +str nom
        +int annee
        +list~str~ technologies
        +list~str~ details
        +list~str~ realisations
    }

    class ProfilCandidat {
        +Identite identite
        +list~str~ competences
        +list~str~ domaines_probables
        +list~Formation~ formations
        +list~Experience~ experiences
        +list~Projet~ projets
    }

    class OffreEmploi {
        +str titre
        +str description
        +list~str~ competences_obligatoires
        +list~str~ competences_souhaitees
    }

    class RequeteMatching {
        +list~str~ competences_candidat
        +OffreEmploi offre
    }

    class RequeteMatchingTexte {
        +list~str~ competences_candidat
        +str texte_offre
    }

    class ReponseAnalyseCV {
        +str filename
        +int size_bytes
        +int nombre_pages
        +int nombre_caracteres
        +int nombre_liens_pdf
        +list~int~ pages_ocr
        +list~int~ pages_sans_texte
        +bool ocr_utilise
        +ProfilCandidat profil_candidat
        +str message
    }

    ModeleCV <|-- Liens
    ModeleCV <|-- Identite
    ModeleCV <|-- Formation
    ModeleCV <|-- Experience
    ModeleCV <|-- Projet
    ModeleCV <|-- ProfilCandidat
    ModeleCV <|-- ReponseAnalyseCV

    Identite "1" *-- "1" Liens
    ProfilCandidat "1" *-- "1" Identite
    ProfilCandidat "1" *-- "0..*" Formation
    ProfilCandidat "1" *-- "0..*" Experience
    ProfilCandidat "1" *-- "0..*" Projet

    ReponseAnalyseCV "1" *-- "1" ProfilCandidat
    RequeteMatching "1" *-- "1" OffreEmploi
```

## 6. Diagramme d'activité

```mermaid
flowchart TD
    START((Début)) --> A[Importer le CV et saisir l'offre]
    A --> B{Confirmation utilisateur ?}

    B -->|Non| C[Afficher un avertissement]
    C --> A

    B -->|Oui| D{Entrées valides ?}
    D -->|Non| E[Afficher une erreur]
    E --> A

    D -->|Oui| F[Envoyer la requête au backend]
    F --> G{Offre et PDF acceptés ?}

    G -->|Non| H[Retourner une erreur HTTP]
    H --> E

    G -->|Oui| I[Extraire le texte du PDF]

    I --> J{Page sans texte natif ?}
    J -->|Oui| K[Appliquer OCR]
    J -->|Non| L[Conserver le texte natif]
    K --> M[Assembler les textes]
    L --> M

    M --> N[Identifier les sections du CV]
    N --> O[Extraire les informations]
    O --> P[Construire le profil candidat]
    P --> Q[Classifier les domaines professionnels]

    Q --> R[Structurer l'offre d'emploi]
    R --> S{Offre exploitable ?}
    S -->|Non| H
    S -->|Oui| T[Calculer le matching]

    T --> U[Construire le prompt]
    U --> V[Interroger Gemini]
    V --> W{Réponse valide ?}

    W -->|Oui| X[Conserver les questions Gemini]
    W -->|Non ou erreur API| Y[Générer les questions classiques]

    Y --> Z[Personnaliser les questions]
    X --> AA[Assembler les résultats]
    Z --> AA

    AA --> AB[Retourner la réponse JSON]
    AB --> AC[Afficher les trois onglets]
    AC --> END((Fin))

    classDef error fill:#fee2e2,stroke:#dc2626,color:#7f1d1d
    classDef success fill:#dcfce7,stroke:#16a34a,color:#14532d
    classDef decision fill:#fef3c7,stroke:#d97706,color:#78350f
    class C,E,H error
    class X,AA,AB,AC success
    class B,D,G,J,S,W decision
```

## 7. Diagramme de séquence

```mermaid
sequenceDiagram
    actor R as Recruteur
    participant UI as Streamlit
    participant API as FastAPI
    participant PDF as PDF / OCR
    participant CV as CV Analyzer
    participant OFF as Offre Parser
    participant MAT as Matching
    participant Q as Questions LLM
    participant G as Gemini API
    participant FB as Générateur classique

    R->>UI: Importer CV et saisir offre
    R->>UI: Confirmer le traitement
    R->>UI: Lancer l'analyse

    UI->>API: POST /entretien/pdf

    API->>API: Vérifier les entrées

    API->>PDF: Extraire le texte et les liens

    loop Pour chaque page
        PDF->>PDF: Extraire le texte natif
        opt Texte natif vide
            PDF->>PDF: Appliquer OCR Tesseract
        end
    end

    PDF-->>API: Texte, liens et métadonnées

    API->>CV: Construire le profil
    CV->>CV: Extraire les sections
    CV->>CV: Extraire les informations
    CV->>CV: Classifier les domaines
    CV-->>API: Profil candidat

    API->>OFF: Analyser le texte de l'offre
    OFF-->>API: Offre structurée

    API->>MAT: Comparer compétences et exigences
    MAT-->>API: Scores et correspondances

    API->>Q: Générer les questions
    Q->>Q: Déterminer le nombre attendu
    Q->>Q: Construire le prompt
    Q->>G: Envoyer le contexte professionnel

    alt Gemini retourne une réponse valide
        G-->>Q: Réponse JSON
        Q->>Q: Valider structure et règles métier
        Q-->>API: Questions Gemini
    else Erreur Gemini ou réponse invalide
        G-->>Q: Erreur ou réponse non conforme
        Q-->>API: Échec de génération ou validation
        API->>FB: Générer les questions classiques
        FB->>FB: Personnaliser avec les projets
        FB->>FB: Personnaliser avec les expériences
        FB-->>API: Questions personnalisées
    end

    API-->>UI: Profil, matching et questions
    UI-->>R: Afficher les résultats
```

## 8. Flux de données et confidentialité

```mermaid
flowchart TD
    R[Recruteur]

    R --> PDF[CV PDF]
    R --> OFF[Texte de l'offre]

    subgraph LOCAL["Zone de traitement local"]
        PDF --> EX[Extraction PDF et OCR]
        EX --> P[Profil candidat complet]

        P --> ID[Identité et coordonnées]
        P --> C[Compétences]
        P --> F[Formations]
        P --> E[Expériences]
        P --> PR[Projets]
        P --> D[Domaines professionnels]

        OFF --> O[Offre structurée]

        C --> M[Matching]
        O --> M

        C --> CTX[Contexte Gemini]
        E --> CTX
        PR --> CTX
        O --> CTX
        M --> CTX

        ID --> RES[Résultats API]
        F --> RES
        D --> RES
        C --> RES
        E --> RES
        PR --> RES
        M --> RES

        VAL[Validation des questions] --> RES
        FB[Générateur classique] --> RES
        VAL -->|Réponse invalide| FB
    end

    subgraph EXT["Service externe"]
        G[Google Gemini API]
    end

    CTX -->|Contexte JSON et instructions| G
    G -->|Réponse générée| VAL
    G -.->|Erreur API| FB

    RES --> UI[Interface Streamlit]
    UI --> R

    classDef personal fill:#fee2e2,stroke:#dc2626,color:#7f1d1d
    classDef external fill:#fef3c7,stroke:#d97706,color:#78350f
    classDef local fill:#dcfce7,stroke:#16a34a,color:#14532d
    class ID,PDF personal
    class G,CTX external
    class M,VAL,FB local
```

## 9. Conclusion

L'architecture de CV2Career repose sur une organisation modulaire,
une séparation entre les traitements locaux et externes,
ainsi que des mécanismes de validation et de fallback.

Cette conception favorise l'explicabilité, la maintenabilité
et la robustesse du prototype.
