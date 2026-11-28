"""Quiz de départ (15 questions, avant le swipe) — propriétaire : Pablo.

Logique pure (sans Streamlit) pour pouvoir la tester. Une question par écran.
Questions 1 à 5 (pseudo et âge, situation, diplômes, spécialités, ce que tu cherches) : obligatoires
(« Continuer » grisé tant que la réponse n'est pas valide : voir reponse_valide).
Questions 6 à 15 : engine/questionnaires/general.py, facultatives (« Passer »).
Listes fermées lues dans data/referentiel_situations.csv et data/referentiel_diplomes.csv
(RÉEL, nomenclatures officielles du ministère, à vérifier par Axel) : aucun texte libre sauf le pseudo.
Jamais de nom, prénom, adresse ni revenus demandés.
"""

from pathlib import Path

import pandas as pd

from engine.questionnaires import general as _general

DOSSIER_DATA = Path(__file__).resolve().parent.parent / "data"
CHEMIN_SITUATIONS = DOSSIER_DATA / "referentiel_situations.csv"
CHEMIN_DIPLOMES = DOSSIER_DATA / "referentiel_diplomes.csv"
COLONNES_REFERENTIEL = ["categorie", "libelle", "etiquette", "source"]


def charger_referentiel(chemin) -> pd.DataFrame:
    """Référentiel (categorie, libelle, etiquette, source), lignes vides retirées, ordre du fichier."""
    df = pd.read_csv(chemin, dtype=str, keep_default_na=False, encoding="utf-8")
    df = df[[c for c in COLONNES_REFERENTIEL if c in df.columns]]
    for col in df.columns:
        df[col] = df[col].str.strip()
    return df[(df["categorie"] != "") & (df["libelle"] != "")].reset_index(drop=True)


def charger_situations() -> pd.DataFrame:
    return charger_referentiel(CHEMIN_SITUATIONS)


def charger_diplomes() -> pd.DataFrame:
    return charger_referentiel(CHEMIN_DIPLOMES)


def situations_par_categorie(df: pd.DataFrame) -> dict:
    """{catégorie: [libellés]}, dans l'ordre du fichier."""
    resultat = {}
    for cat, lib in zip(df["categorie"], df["libelle"]):
        resultat.setdefault(cat, []).append(lib)
    return resultat


def categorie_de(situation: str | None, df: pd.DataFrame) -> str | None:
    lignes = df.loc[df["libelle"] == situation, "categorie"]
    return lignes.iloc[0] if len(lignes) else None


# --- Listes fixes ---------------------------------------------------------------------------

PSEUDO_MAX = 20
AGES = ["Moins de 15 ans"] + [f"{a} ans" for a in range(15, 26)] + ["Plus de 25 ans"]
OBJECTIFS = [
    "Première orientation",
    "Me réorienter",
    "Reprendre des études",
    "Je ne sais pas encore",
]
AUCUN_DIPLOME = "Aucun diplôme"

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
# 3 spécialités en première, 2 en terminale.
NB_SPECIALITES = {"Première générale": 3, "Terminale générale": 2}


def demande_specialites(situation: str | None) -> bool:
    return situation in NB_SPECIALITES


def nb_specialites_max(situation: str | None) -> int:
    return NB_SPECIALITES.get(situation, 0)


def valider_pseudo(pseudo: str | None) -> str | None:
    """Message d'erreur, ou None si le pseudo est accepté (vide accepté : il est facultatif)."""
    pseudo = (pseudo or "").strip()
    if not pseudo:
        return None
    if len(pseudo) > PSEUDO_MAX:
        return f"{PSEUDO_MAX} caractères au maximum."
    if not all(c.isalnum() for c in pseudo):
        return "Seulement des lettres et des chiffres (pas d'espace ni de symbole)."
    return None


def diplomes_coherents(diplomes: list | None) -> list:
    """« Aucun diplôme » ne peut pas aller avec un autre diplôme : on garde les autres."""
    diplomes = list(diplomes or [])
    if AUCUN_DIPLOME in diplomes and len(diplomes) > 1:
        diplomes.remove(AUCUN_DIPLOME)
    return diplomes


# --- Parcours : le quiz de départ (15 questions, une par écran) ------------------------------
# 1 à 5 : ici, réponses dans st.session_state["profil"], obligatoires (pas de « Passer »).
# 6 à 15 : engine/questionnaires/general.py, réponses dans st.session_state[<clé>], facultatives.

PSEUDO, SITUATION, DIPLOMES, SPECIALITES_ETAPE, OBJECTIF = (
    "pseudo", "situation", "diplomes", "specialites", "objectif",
)
ETAPES_PROFIL = [PSEUDO, SITUATION, DIPLOMES, SPECIALITES_ETAPE, OBJECTIF]
ETAPES_QUESTIONS = [q["cle"] for q in _general.QUESTIONS]
ETAPES = ETAPES_PROFIL + ETAPES_QUESTIONS
TITRES_ETAPES = {
    PSEUDO: "Ton pseudo et ton âge",
    SITUATION: "Ta situation actuelle",
    DIPLOMES: "Tes diplômes",
    SPECIALITES_ETAPE: "Tes spécialités",
    OBJECTIF: "Ce que tu cherches",
} | {q["cle"]: q["texte"] for q in _general.QUESTIONS}
# Étapes sans bouton « Passer » : il faut y répondre pour continuer (règle de Charles).
ETAPES_OBLIGATOIRES = set(ETAPES_PROFIL)
MESSAGE_REPONSE = "Réponds à cette question pour continuer."
MESSAGES_ETAPES = {PSEUDO: "Choisis un pseudo pour continuer."}
# Champs du profil remplis par chaque étape 1 à 5.
CHAMPS_ETAPES = {
    PSEUDO: ["pseudo", "age"],
    SITUATION: ["categorie", "situation", "specialites"],
    DIPLOMES: ["diplomes"],
    SPECIALITES_ETAPE: ["specialites"],
    OBJECTIF: ["objectif"],
}


def reponse_valide(etape, profil: dict | None) -> bool:
    """Réponse de base de l'étape valide ? (la précision de formation est vérifiée à part).

    Pseudo + âge : pseudo valide et âge choisi ; situation : catégorie et situation ;
    diplômes : au moins un ; spécialités : entre 1 et le maximum ; objectif : une option.
    Étapes 6 à 15 : toujours True (facultatives).
    """
    profil = profil or {}
    if etape == PSEUDO:
        pseudo = (profil.get("pseudo") or "").strip()
        return bool(pseudo) and valider_pseudo(pseudo) is None and profil.get("age") in AGES
    if etape == SITUATION:
        return bool(profil.get("categorie")) and bool(profil.get("situation"))
    if etape == SPECIALITES_ETAPE:
        n = len(profil.get("specialites") or [])
        return 1 <= n <= max(nb_specialites_max(profil.get("situation")), 1)
    if etape == DIPLOMES:
        return len(profil.get("diplomes") or []) >= 1
    if etape == OBJECTIF:
        return profil.get("objectif") in OBJECTIFS
    return True


def message_etape(etape, profil: dict | None) -> str:
    """Message affiché sous « Continuer » grisé."""
    profil = profil or {}
    if etape == PSEUDO:
        pseudo = (profil.get("pseudo") or "").strip()
        if not pseudo:
            return "Choisis un pseudo pour continuer."
        if valider_pseudo(pseudo):
            return "Corrige ton pseudo pour continuer."
        return "Choisis ton âge pour continuer."
    if etape == SPECIALITES_ETAPE and len(profil.get("specialites") or []) > nb_specialites_max(
            profil.get("situation")):
        return f"{nb_specialites_max(profil.get('situation'))} spécialités au maximum."
    return MESSAGES_ETAPES.get(etape, MESSAGE_REPONSE)

def etapes(situation: str | None) -> list:
    """Étapes affichées : « Tes spécialités » seulement en 1re ou Tle générale."""
    return [e for e in ETAPES if e != SPECIALITES_ETAPE or demande_specialites(situation)]


def _index(etape, liste) -> int:
    return liste.index(etape) if etape in liste else 0


def numero_etape(etape, situation) -> tuple:
    """(numéro à partir de 1, nombre d'étapes)."""
    liste = etapes(situation)
    return _index(etape, liste) + 1, len(liste)


def etape_suivante(etape, situation) -> str | None:
    """Étape suivante, ou None après la dernière (on lance le quiz de cartes)."""
    liste = etapes(situation)
    i = _index(etape, liste) + 1
    return liste[i] if i < len(liste) else None


def etape_precedente(etape, situation) -> str | None:
    """Étape précédente, ou None avant la première (retour à l'accueil)."""
    liste = etapes(situation)
    i = _index(etape, liste) - 1
    return liste[i] if i >= 0 else None


def nettoyer_profil(profil: dict, situations: pd.DataFrame, diplomes: pd.DataFrame) -> dict:
    """Profil final : seules les valeurs des listes officielles sont gardées, le reste vaut None/[].

    Clés : pseudo, age, categorie, situation, specialites, diplomes, objectif, plus texte_aime,
    texte_attire, texte_refuse (toujours vides, lus par l'écran des résultats).
    """
    profil = profil or {}
    pseudo = (profil.get("pseudo") or "").strip()
    situation = profil.get("situation")
    if situation not in set(situations["libelle"]):
        situation = None
    categorie = categorie_de(situation, situations) if situation else profil.get("categorie")
    if categorie not in set(situations["categorie"]):
        categorie = None
    specialites = []
    if demande_specialites(situation):
        specialites = [s for s in profil.get("specialites") or [] if s in SPECIALITES]
        specialites = specialites[:nb_specialites_max(situation)]
    connus = set(diplomes["libelle"])
    return {
        "pseudo": pseudo if pseudo and valider_pseudo(pseudo) is None else None,
        "age": profil.get("age") if profil.get("age") in AGES else None,
        "categorie": categorie,
        "situation": situation,
        "specialites": specialites,
        "diplomes": diplomes_coherents([d for d in profil.get("diplomes") or [] if d in connus]),
        "objectif": profil.get("objectif") if profil.get("objectif") in OBJECTIFS else None,
        "texte_aime": "",
        "texte_attire": "",
        "texte_refuse": "",
    }
