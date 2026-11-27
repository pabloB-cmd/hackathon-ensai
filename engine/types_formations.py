"""Types de formation de metiers.csv (formationIds, ex. but_sd) → formations Parcoursup — propriétaire : Pablo.

Table : data/types_formations.csv (HYPOTHÈSE de l'équipe), une ligne par type :
- Fili : filière très agrégée Parcoursup (« ; » si plusieurs) ; vide = toutes les filières ;
- filiere_exacte : valeurs possibles de fil_lib_voe_acc (« ; »), sans tenir compte des accents/majuscules ;
- mots_cles : au moins un mot-clé (mot entier, sans accents) dans les libellés de la formation ;
- avec_etablissement : « oui » = on cherche aussi les mots-clés dans le nom de l'établissement.
Toutes les conditions remplies doivent être vraies. Fili, filiere_exacte et mots_cles tous vides
→ aucune formation (ex. CAP et bac pro, hors Parcoursup) : « information non disponible ».
Les formations trouvées sont RÉELLES (Parcoursup 2025) ; le lien avec le type est une HYPOTHÈSE.
"""

import re
from functools import lru_cache
from pathlib import Path

import pandas as pd

from engine.profil import normaliser

RACINE = Path(__file__).resolve().parent.parent
CHEMIN_TYPES = RACINE / "data" / "types_formations.csv"
CHEMIN_FORMATIONS = RACINE / "data" / "formations.csv"
LIBELLES = ["LIB_FOR_VOE_INS", "form_lib_voe_acc", "fil_lib_voe_acc", "detail_forma"]
COLONNES_LUES = LIBELLES + ["G_EA_LIB_VX", "Fili", "cod_aff_form", "apprentissage", "dep_lib"]
ETIQUETTE_LIEN = "Lien type de formation → Parcoursup : HYPOTHÈSE (filière + mots-clés du libellé)"


def _liste(texte) -> list[str]:
    return [x.strip() for x in str(texte or "").split(";") if x.strip()]


def motif(mots: list[str]) -> re.Pattern | None:
    """Motif « mot entier » sans accents ; espace et tiret interchangeables. Liste vide → None."""
    parties = []
    for mot in mots:
        morceaux = [re.escape(m) for m in re.split(r"[\s\-]+", normaliser(mot)) if m]
        if morceaux:
            parties.append(r"[\s\-]+".join(morceaux))
    if not parties:
        return None
    return re.compile(r"(?<![a-z0-9])(?:" + "|".join(parties) + r")(?![a-z0-9])")


def charger_types(chemin=CHEMIN_TYPES) -> pd.DataFrame:
    return pd.read_csv(chemin, dtype=str, keep_default_na=False, encoding="utf-8")


def preparer_formations(formations: pd.DataFrame) -> pd.DataFrame:
    """Ajoute les textes normalisés utilisés pour la recherche (aussi utilisé par les tests)."""
    f = formations.copy()
    for col in COLONNES_LUES:
        if col not in f.columns:
            f[col] = ""
    f = f.fillna("")
    f["_libelles"] = f[LIBELLES].astype(str).agg(" | ".join, axis=1).map(normaliser)
    f["_etablissement"] = f["G_EA_LIB_VX"].astype(str).map(normaliser)
    f["_filiere"] = f["fil_lib_voe_acc"].astype(str).map(normaliser).str.strip()
    return f


def masque_type(regle, formations: pd.DataFrame) -> pd.Series:
    """Formations (préparées) qui correspondent à une ligne de types_formations.csv."""
    filis, exactes, mots = _liste(regle["Fili"]), _liste(regle["filiere_exacte"]), _liste(regle["mots_cles"])
    garde = pd.Series(True, index=formations.index)
    if not (filis or exactes or mots):
        return ~garde
    if filis:
        garde &= formations["Fili"].isin(filis)
    if exactes:
        garde &= formations["_filiere"].isin({normaliser(e) for e in exactes})
    m = motif(mots)
    if m is not None:
        texte = formations["_libelles"]
        if str(regle.get("avec_etablissement", "")).strip().lower() == "oui":
            texte = texte + " | " + formations["_etablissement"]
        garde &= texte.str.contains(m)
    return garde


def index_types(types: pd.DataFrame, formations: pd.DataFrame) -> dict[str, list[str]]:
    """{type_id: [cod_aff_form]} pour toute la table."""
    f = preparer_formations(formations)
    return {r["type_id"]: f.loc[masque_type(r, f), "cod_aff_form"].astype(str).tolist()
            for _, r in types.iterrows()}


@lru_cache(maxsize=None)
def _index_reel() -> dict[str, list[str]]:
    formations = pd.read_csv(CHEMIN_FORMATIONS, dtype=str, keep_default_na=False, encoding="utf-8",
                             usecols=lambda c: c in COLONNES_LUES)
    return index_types(charger_types(), formations)


def formations_du_type(type_id: str, index: dict | None = None) -> list[str]:
    """cod_aff_form des formations Parcoursup d'un type (liste vide si type inconnu ou sans lien)."""
    return list((index if index is not None else _index_reel()).get(type_id, []))


def formations_des_types(types: list[str], index: dict | None = None) -> list[str]:
    """Union, sans doublon et dans l'ordre, des formations de plusieurs types."""
    return list(dict.fromkeys(c for t in types for c in formations_du_type(t, index)))
