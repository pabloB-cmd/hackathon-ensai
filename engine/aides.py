"""« Mes aides financières » : aides PROBABLES selon un questionnaire court — propriétaire : Charles.

Questions inspirées des simulateurs officiels (1jeune1solution, simulateur de bourse du CROUS, CAF).
Les règles sont dans data/aides.csv (HYPOTHÈSE de l'équipe, à vérifier par Axel) : AUCUN montant ni barème,
seulement « éligibilité probable, à confirmer » et le lien du simulateur officiel.
Format des conditions : « cle=val1|val2 ; cle!=val » (toutes vraies) ; vide → toujours proposée.
"""

from functools import lru_cache

import pandas as pd

from engine.profil import RACINE

CHEMIN = RACINE / "data" / "aides.csv"

QUESTIONS = [
    ("age", "Ton âge", ["Moins de 18 ans", "18 à 20 ans", "21 à 25 ans", "26 à 29 ans", "30 ans ou plus"]),
    ("statut", "Ta situation", ["Lycéen", "Étudiant", "Alternant", "En emploi"]),
    ("logement", "Où vis-tu (ou vivras-tu) pendant tes études ?",
     ["Chez mes parents", "En location", "En logement CROUS"]),
    ("revenus", "Revenus annuels de tes parents (ordre de grandeur)",
     ["Modestes", "Moyens", "Élevés", "Je ne sais pas"]),
    ("fratrie", "Frères et sœurs à charge de tes parents", ["Aucun", "1", "2", "3 ou plus"]),
    ("distance", "Distance entre le domicile de tes parents et ton lieu d'études",
     ["Moins de 30 km", "Entre 30 et 250 km", "Plus de 250 km", "Je ne sais pas encore"]),
    ("alternance", "Es-tu (ou seras-tu) en alternance ?", ["Oui", "Non"]),
]
PREFIXE = "aide_"  # clés session_state : aide_age, aide_statut…
MENTION = "Éligibilité probable, à confirmer"


@lru_cache(maxsize=1)
def charger_aides() -> pd.DataFrame:
    if not CHEMIN.exists():
        return pd.DataFrame(columns=["id", "nom", "conditions", "explication", "lien_simulateur", "etiquette"])
    return pd.read_csv(CHEMIN, dtype=str, keep_default_na=False, encoding="utf-8")


def condition_vraie(conditions: str, reponses: dict) -> bool:
    for morceau in [c.strip() for c in str(conditions or "").split(";") if c.strip()]:
        if "!=" in morceau:
            cle, valeurs = morceau.split("!=", 1)
            if reponses.get(cle.strip()) in valeurs.split("|"):
                return False
        else:
            cle, valeurs = morceau.split("=", 1)
            if reponses.get(cle.strip()) not in valeurs.split("|"):
                return False
    return True


def aides_probables(reponses: dict) -> list[dict]:
    """Aides dont toutes les conditions sont vraies, dans l'ordre de data/aides.csv."""
    return [dict(r) for _, r in charger_aides().iterrows() if condition_vraie(r["conditions"], reponses)]
