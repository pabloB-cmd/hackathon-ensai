"""Compatibilité en % des domaines et des métiers — propriétaire : Charles. HYPOTHÈSE de l'équipe.

Score relatif : le meilleur vaut 100 %, le moins bon 0 %, les autres au prorata
(100 × (score − min) / (max − min)). Ça départage vraiment : ce n'est pas un taux absolu où presque
tout dépasserait 75 %. Ce n'est pas un test validé, seulement un ordre de pistes à explorer.
"""

import pandas as pd

from engine.profil import score_domaine

SEUIL_AFFICHAGE = 75  # en plus des 3 premiers, les domaines à 75 % ou plus sont affichés
NB_TOUJOURS = 3


def pourcentages(scores: dict) -> dict:
    """{clé: score} → {clé: % entier}. Tous les scores égaux → {} (rien ne départage : pas de %)."""
    if not scores:
        return {}
    haut, bas = max(scores.values()), min(scores.values())
    if haut <= bas:
        return {}
    return {k: round(100 * (v - bas) / (haut - bas)) for k, v in scores.items()}


def scores_domaines(scores_riasec: dict, domaines: pd.DataFrame, ajustements: dict | None = None) -> dict:
    """Score de chaque domaine (même calcul que engine.profil.meilleurs_domaines, sans filtre ni tri)."""
    ajustements = ajustements or {}
    return {d["id"]: score_domaine(scores_riasec, d["codes_riasec"]) + ajustements.get(d["id"], {}).get("bonus", 0.0)
            for _, d in domaines.iterrows()}


def domaines_a_afficher(scores: dict) -> list[tuple[str, int]]:
    """[(id, %)] : les 3 meilleurs toujours, puis tous les autres à SEUIL_AFFICHAGE % ou plus, du plus haut au
    plus bas. Un domaine au score ≤ 0 n'est jamais proposé (sans 👍, pas de piste)."""
    pct = pourcentages(scores)
    candidats = sorted((k for k, v in scores.items() if v > 0), key=lambda k: -scores[k])
    if not pct:  # un seul domaine possible, ou tous égaux
        return [(k, 100) for k in candidats[:NB_TOUJOURS]]
    return [(k, pct[k]) for i, k in enumerate(candidats) if i < NB_TOUJOURS or pct[k] >= SEUIL_AFFICHAGE]
