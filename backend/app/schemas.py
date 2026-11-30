
from pydantic import BaseModel, ConfigDict, Field


# Configuration commune
class ModeleCV(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        strict=True
    )


# Liens professionnels
class Liens(ModeleCV):
    linkedin: str | None
    github: str | None


# Informations personnelles
class Identite(ModeleCV):
    nom: str | None
    email: str | None
    telephone: str | None
    liens: Liens


# Formation académique
class Formation(ModeleCV):
    intitule: str
    periode: str
    description: str


# Expérience professionnelle
class Experience(ModeleCV):
    entreprise: str
    periode: str
    poste: str | None
    localisation: str | None
    details: list[str]
    missions: list[str]


# Projet technique
class Projet(ModeleCV):
    nom: str
    annee: int
    technologies: list[str]
    details: list[str]
    realisations: list[str]


# Profil candidat complet
class ProfilCandidat(ModeleCV):
    identite: Identite
    competences: list[str]
    domaines_probables: list[str]
    formations: list[Formation]
    experiences: list[Experience]
    projets: list[Projet]


class ReponseAnalyseCV(ModeleCV):
    filename: str
    size_bytes: int
    nombre_pages: int
    nombre_caracteres: int
    nombre_liens_pdf: int
    pages_ocr: list[int]
    pages_sans_texte: list[int]
    ocr_utilise: bool
    profil_candidat: ProfilCandidat
    message: str



class OffreEmploi(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        strict=True
    )

    titre: str
    description: str

    competences_obligatoires: list[str]

    competences_souhaitees: list[str] = Field(
        default_factory=list
    )


class RequeteMatching(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        strict=True
    )

    competences_candidat: list[str]

    offre: OffreEmploi


class RequeteMatchingTexte(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        strict=True
    )

    competences_candidat: list[str]

    texte_offre: str
