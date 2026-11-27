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


# --- Parcours en plusieurs pages ---------------------------------------------------------

NB_ETAPES = 6
TITRES_ETAPES = {
    1: "Ton pseudo",
    2: "Ta formation actuelle",
    3: "Quelques précisions",
    4: "Ton niveau",
    5: "Tes envies",
    6: "Ce que tu cherches",
}
ETAPES_OBLIGATOIRES = {2}

SPECIALITES_PAGE, SERIE_PAGE, VOIE_PRO_PAGE, ETABLISSEMENT_PAGE = (
    "specialites", "serie", "voie_pro", "etablissement",
)

UNIVERSITE, ECOLE, BTS_BUT, CPGE, ETAB_AUTRE = (
    "Université", "École (ingénieurs, commerce, art…)", "BTS / BUT", "CPGE", "Autre",
)
TYPES_ETABLISSEMENT = [UNIVERSITE, ECOLE, BTS_BUT, CPGE, ETAB_AUTRE]

# Tranches de moyenne générale : jamais de note exacte.
TRANCHES_NIVEAU = ["Moins de 10", "10-12", "12-14", "14-16", "Plus de 16"]

MODES_APPRENTISSAGE = ["Par la pratique", "Par la théorie", "Les deux"]

# Champs du profil remplis par chaque page (pour « Passer » et le nettoyage).
CHAMPS_PAGES = {
    1: ["pseudo"],
    2: ["situation", "situation_autre"],
    3: ["specialites_premiere", "specialites_terminale", "serie", "domaine_pro",
        "type_etablissement", "nom_etablissement"],
    4: ["niveau"],
    5: ["texte_aime", "mode_apprentissage", "texte_attire", "texte_refuse"],
    6: ["objectifs"],
}
CHAMPS_PAGE_3 = {
    SPECIALITES_PAGE: ["specialites_premiere", "specialites_terminale"],
    SERIE_PAGE: ["serie"],
    VOIE_PRO_PAGE: ["domaine_pro"],
    ETABLISSEMENT_PAGE: ["type_etablissement", "nom_etablissement"],
}
CHAMPS_LISTES = {"specialites_premiere", "specialites_terminale", "objectifs"}


def contenu_page_3(situation: str | None) -> str | None:
    """Ce que la page 3 demande selon la formation actuelle ; None = page sautée."""
    if not situation:
        return None
    if demande_specialites(situation):
        return SPECIALITES_PAGE
    cat = categorie(situation)
    if cat == LYCEE_TECHNO:
        return SERIE_PAGE
    if cat == LYCEE_PRO:
        return VOIE_PRO_PAGE
    if cat == SUP and not situation.startswith("En emploi"):
        return ETABLISSEMENT_PAGE
    return None


def serie_techno(situation: str | None) -> str | None:
    """« Terminale technologique — STMG » → « STMG » ; sinon None."""
    if not situation or categorie(situation) != LYCEE_TECHNO or " — " not in situation:
        return None
    serie = situation.split(" — ", 1)[1]
    return serie if serie in SERIES_TECHNO else None


def type_etablissement_probable(situation: str | None) -> str | None:
    """Type d'établissement à pré-sélectionner (modifiable), ou None si on ne sait pas."""
    if not situation:
        return None
    if situation.split(" — ")[0] in ("L1", "L2", "L3"):
        return UNIVERSITE
    if situation in ("BTS", "BUT"):
        return BTS_BUT
    if situation.startswith("CPGE"):
        return CPGE
    if situation.startswith("École"):
        return ECOLE
    return None


def etape_suivante(etape: int, situation: str | None) -> int:
    suivante = etape + 1
    if suivante == 3 and contenu_page_3(situation) is None:
        suivante = 4
    return min(suivante, NB_ETAPES)


def etape_precedente(etape: int, situation: str | None) -> int:
    precedente = etape - 1
    if precedente == 3 and contenu_page_3(situation) is None:
        precedente = 2
    return max(precedente, 1)


def nettoyer_profil(profil: dict) -> dict:
    """Profil final : textes nettoyés, champs sans rapport avec la formation choisie vidés."""
    situation = profil.get("situation")
    contenu = contenu_page_3(situation)
    gardes = set(CHAMPS_PAGE_3.get(contenu, []))
    if not demande_specialites_terminale(situation or ""):
        gardes.discard("specialites_terminale")
    propre = {}
    for champs in CHAMPS_PAGES.values():
        for champ in champs:
            valeur = profil.get(champ)
            if champ in CHAMPS_PAGES[3] and champ not in gardes:
                valeur = None
            if champ == "situation_autre" and situation != SITUATION_AUTRE:
                valeur = None
            if champ in CHAMPS_LISTES:
                propre[champ] = list(valeur or [])
            elif isinstance(valeur, str):
                propre[champ] = valeur.strip() if champ.startswith("texte_") else (valeur.strip() or None)
            else:
                propre[champ] = valeur
    for champ in ("texte_aime", "texte_attire", "texte_refuse"):
        propre[champ] = propre[champ] or ""
    propre["categorie"] = categorie(situation) if situation else None
    return propre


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
