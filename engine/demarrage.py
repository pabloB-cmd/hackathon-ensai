"""Listes et règles de l'écran de démarrage — propriétaire : Pablo.

Logique pure (sans Streamlit) pour pouvoir la tester.
"""

LYCEE_GENERAL, LYCEE_TECHNO, LYCEE_PRO, SUP, AUTRE = (
    "lycee_general", "lycee_techno", "lycee_pro", "sup", "autre",
)

SITUATION_AUTRE = "Autre (je précise)"

SERIES_TECHNO = ["STMG", "STI2D", "STL", "ST2S", "STD2A", "STHR", "S2TMD", "STAV"]

DISCIPLINES_LICENCE = [
    "Droit", "PASS", "LAS", "Économie-gestion", "AES", "Mathématiques", "Informatique",
    "MIASHS", "Physique-chimie", "SVT / biologie", "STAPS", "Psychologie", "Sociologie",
    "Histoire-géographie", "Lettres", "Langues (LLCER, LEA)", "Arts", "Autre discipline",
]

# Les 13 spécialités de la voie générale (cycle terminal, programme en vigueur).
SPECIALITES = [
    "Arts",
    "Biologie-écologie",
    "Éducation physique, pratiques et culture sportives (EPPCS)",
    "Histoire-géographie, géopolitique et sciences politiques (HGGSP)",
    "Humanités, littérature et philosophie (HLP)",
    "Langues, littératures et cultures étrangères et régionales (LLCER)",
    "Littérature, langues et cultures de l'Antiquité (LLCA)",
    "Mathématiques",
    "Numérique et sciences informatiques (NSI)",
    "Physique-chimie",
    "Sciences de la vie et de la Terre (SVT)",
    "Sciences de l'ingénieur",
    "Sciences économiques et sociales (SES)",
]

OBJECTIFS = [
    "Trouver ma voie",
    "Me réorienter",
    "Me spécialiser",
    "Trouver un double diplôme",
]


def _construire_situations() -> dict:
    """{libellé: catégorie}, dans l'ordre d'affichage."""
    s = {
        "Seconde générale et technologique": LYCEE_GENERAL,
        "Seconde professionnelle": LYCEE_PRO,
        "Première générale": LYCEE_GENERAL,
        "Terminale générale": LYCEE_GENERAL,
    }
    for niveau in ["Première", "Terminale"]:
        for serie in SERIES_TECHNO:
            s[f"{niveau} technologique — {serie}"] = LYCEE_TECHNO
    s["Première professionnelle"] = LYCEE_PRO
    s["Terminale professionnelle"] = LYCEE_PRO
    s["CAP"] = LYCEE_PRO
    for niveau in ["L1", "L2", "L3"]:
        for discipline in DISCIPLINES_LICENCE:
            s[f"{niveau} — {discipline}"] = SUP
    for libelle in [
        "BTS", "BUT", "CPGE scientifique", "CPGE économique", "CPGE littéraire",
        "IFSI ou formation paramédicale", "École d'ingénieurs", "École de commerce",
        "École d'art, de design ou d'architecture", "Master",
        "En emploi ou en pause, je veux reprendre des études",
    ]:
        s[libelle] = SUP
    s[SITUATION_AUTRE] = AUTRE
    return s


SITUATIONS = _construire_situations()


def categorie(situation: str) -> str:
    """Catégorie d'une situation de la liste ; inconnue → « autre »."""
    return SITUATIONS.get(situation, AUTRE)


def demande_specialites(situation: str) -> bool:
    """Première ou terminale générale : on propose les spécialités de 1re."""
    return situation in ("Première générale", "Terminale générale")


def demande_specialites_terminale(situation: str) -> bool:
    return situation == "Terminale générale"


def valider_specialites(premiere: list, terminale: list | None = None) -> list:
    """Messages d'avertissement (liste vide si tout va bien). Rien n'est bloquant."""
    messages = []
    if len(premiere) > 3:
        messages.append("En première, on garde 3 spécialités : tu en as coché plus de 3.")
    if terminale is not None and terminale:
        if len(terminale) != 2:
            messages.append("En terminale, on garde 2 spécialités parmi les 3 de première.")
        if not set(terminale) <= set(premiere):
            messages.append("Les spécialités de terminale doivent faire partie de celles de première.")
    return messages
