"""Fiche d'une formation PAR TYPE (BTS, BUT, licence, CPGE…) — propriétaire : Charles.

Contenus génériques par type dans data/fiches_formations.csv (HYPOTHÈSE de l'équipe, à vérifier par Axel) :
rien de précis sur un établissement en particulier. Type inconnu (ex. « Autre formation ») → None.
"""

from functools import lru_cache

import pandas as pd

from engine.profil import RACINE

CHEMIN = RACINE / "data" / "fiches_formations.csv"
# Présentation rédigée (court article) : (colonne, intertitre). « Pour y entrer » commence par le taux
# d'accès Parcoursup réel, ajouté à l'affichage ; « Le rythme » commence par le niveau léger / moyen / intense.
RUBRIQUES = [
    ("semaine", "À quoi ressemble une semaine"),
    ("apprendre", "Ce que tu vas apprendre"),
    ("rythme", "Le rythme"),
    ("entrer", "Pour y entrer"),
    ("apres", "Et après ?"),
]
VOLUMES = {"léger", "moyen", "intense"}


@lru_cache(maxsize=1)
def _fiches() -> dict:
    if not CHEMIN.exists():
        return {}
    df = pd.read_csv(CHEMIN, dtype=str, keep_default_na=False, encoding="utf-8")
    return {r["fili"]: dict(r) for _, r in df.iterrows()}


def fiche_type(fili: str) -> dict | None:
    """{rubrique: texte, ..., "etiquette": …} pour un type Parcoursup (colonne Fili), sinon None."""
    return _fiches().get(str(fili or "").strip())
