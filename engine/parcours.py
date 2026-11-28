"""Mise en forme des écrans Métiers → Fiche métier → Formation — propriétaire : Pablo.

Le classement est dans engine/metiers.py (metiers_du_domaine, formations_du_metier, etablissements).
Ici : seulement des textes courts tirés des données, sans rien inventer. Case vide → A_COMPLETER.
"""

import re
from functools import lru_cache
from pathlib import Path

import pandas as pd

from engine.colonnes import (
    A_COMPLETER, D_DUREE, D_ETIQUETTE, D_FILIERE, FICHIER_DUREES, M_DESCRIPTION, M_DIFFICILES, M_MARCHE,
    M_PREVISION, M_QUOTIDIEN, M_RECRUTEMENT, M_SALAIRE, colonnes_ou_a_completer,
)

DOSSIER_DATA = Path(__file__).resolve().parent.parent / "data"

# metiers.csv (fichier de l'équipe) n'indique aucune source : on l'affiche tel quel.
SOURCE_METIERS = "HYPOTHÈSE · fichier métiers de l'équipe, source : Information à compléter"
SOURCE_SALAIRE = SOURCE_METIERS
SOURCE_BMO = "RÉEL · France Travail, enquête BMO 2026, France entière"
SOURCE_BMO_ABSENTE = "Chiffres France Travail (BMO 2026) absents du fichier métiers"
NOMS_FILIERES = {
    "BTS": "BTS", "BUT": "BUT", "Licence": "Licence", "Licence_Las": "Licence accès santé (LAS)",
    "PASS": "PASS (parcours accès santé)", "CPGE": "Prépa (CPGE)", "Ecole d'Ingénieur": "École d'ingénieurs",
    "Ecole de Commerce": "École de commerce", "IFSI": "IFSI (soins infirmiers)",
    "EFTS": "Travail social (EFTS)", "Autre formation": "Autre formation",
}


def _texte(valeur) -> str:
    return "" if valeur is None or (isinstance(valeur, float) and pd.isna(valeur)) else str(valeur).strip()


def _couper(texte: str, longueur: int) -> str:
    return texte if len(texte) <= longueur else texte[: longueur - 1].rsplit(" ", 1)[0] + "…"


def phrases(texte, n: int) -> list[str]:
    """Les n premières phrases d'un texte (recopiées, sans titre « Xxx : » en tête)."""
    morceaux = re.split(r"(?<=[.!?])\s+", _texte(texte))
    resultat = []
    for p in morceaux:
        p = re.sub(r"^[^.:!?]{2,60}\s:\s+", "", p.strip())  # « Au cœur de l'entreprise : … »
        if len(p) >= 15:
            resultat.append(p)
        if len(resultat) == n:
            break
    return resultat


def phrase(texte, longueur: int = 170) -> str:
    """Une phrase de présentation (description Onisep) ; vide → A_COMPLETER."""
    p = phrases(texte, 1)
    return _couper(p[0], longueur) if p else A_COMPLETER


def ce_que_tu_fais(metier: dict, n: int = 3, longueur: int = 200) -> list[str]:
    """3 puces tirées du texte Onisep « quotidien » (sinon « description ») ; rien → [A_COMPLETER]."""
    p = phrases(metier.get(M_QUOTIDIEN), n) or phrases(metier.get(M_DESCRIPTION), n)
    return [_couper(x, longueur) for x in p] or [A_COMPLETER]


def _milliers(nombre: float) -> str:
    return f"{nombre:,.0f}".replace(",", " ")


def resumer_salaire(texte) -> str:
    """« Entre 1900 et 3166 euros brut par mois » → « 1 900 à 3 166 € brut/mois » ; sinon texte tel quel."""
    t = _texte(texte)
    if not t:
        return A_COMPLETER
    nombres = [float(n) for n in re.findall(r"\d+(?:[.,]\d+)?", t.replace(" ", "").replace(",", "."))]
    brut = " brut/mois" if "brut" in t.lower() and "mois" in t.lower() else ""
    if t.lower().startswith("entre") and len(nombres) >= 2:
        return f"{_milliers(nombres[0])} à {_milliers(nombres[1])} €{brut}"
    if t.lower().startswith(("a partir", "à partir")) and nombres:
        return f"dès {_milliers(nombres[0])} €{brut}"
    return _couper(t, 60)


def _nombre(valeur) -> float | None:
    try:
        return float(_texte(valeur).replace(",", "."))
    except ValueError:
        return None


def chiffres_metier(metier: dict) -> list[dict]:
    """Les 3 grands chiffres de la fiche : [{titre, valeur, source}] ; manquant → A_COMPLETER."""
    recrutement, difficiles = _nombre(metier.get(M_RECRUTEMENT)), _nombre(metier.get(M_DIFFICILES))
    if recrutement:
        valeur_recrut = f"{_milliers(recrutement)} projets"
    elif recrutement == 0:
        valeur_recrut = "0 projet"
    else:
        valeur_recrut = A_COMPLETER
    if recrutement and difficiles is not None:
        valeur_diff = f"{difficiles / recrutement:.0%}".replace("%", " %")
    else:
        valeur_diff = A_COMPLETER
    source_bmo = SOURCE_BMO if recrutement is not None else SOURCE_BMO_ABSENTE
    return [
        {"titre": "Salaire débutant", "valeur": resumer_salaire(metier.get(M_SALAIRE)), "source": SOURCE_SALAIRE},
        {"titre": "Recrutements prévus en 2026", "valeur": valeur_recrut, "source": source_bmo},
        {"titre": "Recrutements jugés difficiles", "valeur": valeur_diff, "source": source_bmo},
    ]


def marche_metier(metier: dict) -> list[tuple[str, str]]:
    """[(titre, texte)] : marché actuel et prévision à la fin des études ; vide → A_COMPLETER."""
    return [("Marché actuel", ou_a_completer(metier.get(M_MARCHE))),
            ("À la fin de tes études", ou_a_completer(metier.get(M_PREVISION)))]


def nom_type_formation(slug: str) -> str:
    """« licence_droit » → « licence droit » (libellé brut du fichier métiers, sans rien ajouter)."""
    return _texte(slug).replace("_", " ") or A_COMPLETER


@lru_cache(maxsize=None)
def charger_durees(dossier: Path = DOSSIER_DATA) -> dict:
    """Fili → (durée, étiquette) ; {} si le fichier manque."""
    chemin = Path(dossier) / FICHIER_DUREES
    if not chemin.exists():
        return {}
    df = colonnes_ou_a_completer(pd.read_csv(chemin, dtype=str, keep_default_na=False, encoding="utf-8"),
                                 [D_FILIERE, D_DUREE, D_ETIQUETTE])
    return {f: (d.strip(), e.strip()) for f, d, e in df.itertuples(index=False)}


def duree_filiere(fili: str, durees: dict | None = None) -> tuple[str, str]:
    """(durée, étiquette) d'une filière ; inconnue ou vide → (A_COMPLETER, "")."""
    durees = charger_durees() if durees is None else durees
    duree, etiquette = durees.get(_texte(fili), ("", ""))
    return (duree or A_COMPLETER), etiquette


def nom_filiere(fili: str) -> str:
    f = _texte(fili)
    return NOMS_FILIERES.get(f, f) or A_COMPLETER


def taux_acces(lignes: list[dict]) -> str:
    """Taux d'accès (Parcoursup 2025) : « 7 % » ou « de 7 % à 95 % » ; aucun → A_COMPLETER."""
    taux = sorted(t for t in (_nombre(l.get("taux_acces")) for l in lignes) if t is not None)
    if not taux:
        return A_COMPLETER
    if taux[0] == taux[-1]:
        return f"{taux[0]:.0f} %"
    return f"de {taux[0]:.0f} % à {taux[-1]:.0f} %"


def ou_a_completer(valeur) -> str:
    return _texte(valeur) or A_COMPLETER
