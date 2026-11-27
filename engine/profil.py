"""Calcul du profil d'intérêts (RIASEC) et des domaines — propriétaire : Pablo.

Méthode (cahier des charges § 6, étiquette HYPOTHÈSE, pas un test validé) :
- score d'un type = nb de 👍 / nb de cartes de ce type répondues (👍 ou 👎), les ⏭ ne comptent pas ;
- score d'un domaine = somme des scores des types de son code, le 1er type compte double.
"""

from pathlib import Path

import pandas as pd

TYPES_RIASEC = ["R", "I", "A", "S", "E", "C"]
NOMS_TYPES = {
    "R": "Réaliste (concret, manuel, technique)",
    "I": "Investigateur (comprendre, analyser)",
    "A": "Artistique (créer, s'exprimer)",
    "S": "Social (aider, enseigner)",
    "E": "Entreprenant (convaincre, diriger)",
    "C": "Conventionnel (organiser, structurer)",
}

OUI, NON, PASSE = "oui", "non", "passe"

RACINE = Path(__file__).resolve().parent.parent
CHEMIN_CARTES = RACINE / "data" / "cartes.csv"


def charger_cartes(chemin=CHEMIN_CARTES) -> pd.DataFrame:
    """Lit cartes.csv (colonnes : id, texte, type_riasec, domaine_exemple, etiquette)."""
    return pd.read_csv(chemin, dtype=str, encoding="utf-8")


def calculer_scores(reponses: dict, cartes: pd.DataFrame) -> dict:
    """reponses : {id_carte: "oui" | "non" | "passe"}.

    Renvoie {type: score entre 0 et 1}. Un type sans aucune réponse 👍/👎
    est absent du résultat (on n'invente pas de 0).
    """
    type_par_carte = dict(zip(cartes["id"], cartes["type_riasec"]))
    oui = {t: 0 for t in TYPES_RIASEC}
    montres = {t: 0 for t in TYPES_RIASEC}
    for id_carte, reponse in reponses.items():
        t = type_par_carte.get(id_carte)
        if t is None or reponse == PASSE:
            continue
        montres[t] += 1
        if reponse == OUI:
            oui[t] += 1
    return {t: oui[t] / montres[t] for t in TYPES_RIASEC if montres[t] > 0}


def score_domaine(scores: dict, codes_riasec: str) -> float:
    """Ex. codes "IC" → 2 × score(I) + score(C). Type sans score → 0."""
    total = 0.0
    for i, t in enumerate(codes_riasec):
        poids = 2 if i == 0 else 1
        total += poids * scores.get(t, 0.0)
    return total


def meilleurs_domaines(scores: dict, domaines: pd.DataFrame, n: int = 3) -> pd.DataFrame:
    """domaines : colonnes id, nom, codes_riasec… Renvoie les n meilleurs avec une colonne score."""
    resultat = domaines.copy()
    resultat["score"] = resultat["codes_riasec"].apply(lambda c: score_domaine(scores, c))
    return resultat.sort_values("score", ascending=False).head(n)
