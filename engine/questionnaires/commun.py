"""Outils communs au quiz de départ (questions 6 à 15) et au bloc « Lieu » — propriétaire : Pablo.

Logique pure (sans Streamlit). Toutes les questions sont facultatives : une réponse
absente (None, "" ou []) ne doit jamais faire planter ni filtrer quoi que ce soit.
"""

import re
from functools import lru_cache

import pandas as pd

from engine.profil import RACINE, normaliser

DUREE = "2-3 min"
CHEMIN_FORMATIONS = RACINE / "data" / "formations.csv"

# Types de questions (l'écran Streamlit choisit le widget selon le type).
CHOIX = "choix"                  # une seule réponse
MULTI = "multi"                  # plusieurs réponses (clé "max" facultative)
LISTE = "liste"                  # liste déroulante avec recherche
TEXTE = "texte"                  # texte libre court
TEXTE_OU_RIEN = "texte_ou_rien"  # texte libre + case « pas encore d'idée »


def question(cle, texte, type_, pourquoi, options=None, **extra) -> dict:
    return {"cle": cle, "texte": texte, "type": type_, "pourquoi": pourquoi,
            "options": list(options or []), **extra}


def est_vide(valeur) -> bool:
    return valeur is None or (isinstance(valeur, (str, list, tuple, set)) and len(valeur) == 0) \
        or (isinstance(valeur, str) and not valeur.strip())


def valeur(reponses, cle):
    """Réponse unique, ou None si absente/vide."""
    v = (reponses or {}).get(cle)
    return None if est_vide(v) else v


def liste(reponses, cle) -> list:
    """Réponse à choix multiples, toujours sous forme de liste (vide si absente)."""
    v = valeur(reponses, cle)
    if v is None:
        return []
    return list(v) if isinstance(v, (list, tuple, set)) else [v]


def texte(reponses, cle) -> str:
    v = valeur(reponses, cle)
    return v.strip() if isinstance(v, str) else ""


def joindre(elements) -> str:
    """["a", "b", "c"] → « a, b et c »."""
    elements = [str(e) for e in elements if str(e).strip()]
    if len(elements) <= 1:
        return "".join(elements)
    return ", ".join(elements[:-1]) + " et " + elements[-1]


def en_minuscule(texte_option: str) -> str:
    return texte_option[:1].lower() + texte_option[1:] if texte_option else texte_option


@lru_cache(maxsize=1)
def formations_reduites() -> pd.DataFrame:
    """Colonnes de data/formations.csv utiles aux questionnaires (lecture seule, Parcoursup 2025).

    Colonne ajoutée : libelle_norm (libellés normalisés, pour chercher un métier).
    Fichier absent → tableau vide (l'appli continue de marcher).
    """
    colonnes = ["LIB_FOR_VOE_INS", "fil_lib_voe_acc", "detail_forma", "dep_lib", "region_etab_aff", "Fili"]
    if not CHEMIN_FORMATIONS.exists():
        return pd.DataFrame(columns=colonnes + ["libelle_norm"])
    df = pd.read_csv(CHEMIN_FORMATIONS, dtype=str, usecols=colonnes, keep_default_na=False,
                     encoding="utf-8")
    df["libelle_norm"] = (df["LIB_FOR_VOE_INS"] + " " + df["fil_lib_voe_acc"] + " "
                          + df["detail_forma"]).map(normaliser)
    return df


def motif_mot(mot: str) -> str:
    """Motif regex « mot entier », accents ignorés, « s » ou « x » final toléré."""
    return r"(?<!\w)" + re.escape(normaliser(mot).strip()) + r"[sx]?(?!\w)"
