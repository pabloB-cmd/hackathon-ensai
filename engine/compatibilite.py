"""Pourcentages de compatibilité (domaines et métiers) — propriétaire : Pablo.

Méthode de l'équipe (HYPOTHÈSE), pas un test validé ni un verdict. Logique pure, sans Streamlit.

Domaine : score du domaine (engine.profil.meilleurs_domaines : RIASEC + bonus) divisé par le score
maximal du RIASEC seul pour ce domaine (1er type compté double : nombre de lettres + 1), ramené
entre 0 et 100. Les bonus (cartes du domaine, matières) peuvent compléter jusqu'à 100 %.
On affiche tous les domaines ≥ SEUIL_DOMAINE (70 %) ; sinon les 3 meilleurs, avec un message.

Métier : part du domaine (le % du domaine, ou 50 % si inconnu) modulée par le score du métier
(engine.score_metiers.classer) comparé au meilleur score positif du domaine :
% = part × (0,75 + 0,25 × score / meilleur score), borné entre 0 et 100.
"""

import pandas as pd

SEUIL_DOMAINE = 70
NB_DOMAINES_SECOURS = 3
MESSAGE_MOYEN = "Compatibilité moyenne : réponds à plus de cartes"
PART_DOMAINE_INCONNUE = 50
ETIQUETTE = "HYPOTHÈSE (méthode de l'équipe)"


def _borner(x: float) -> int:
    return int(round(max(0.0, min(100.0, x))))


def pourcentage_domaine(score: float, codes_riasec: str) -> int:
    """Score d'un domaine → % (0-100). Sans code RIASEC : 0."""
    maximum = len(str(codes_riasec or "")) + 1 if codes_riasec else 0
    return _borner(100 * score / maximum) if maximum else 0


def domaines_compatibles(classement: pd.DataFrame) -> tuple[pd.DataFrame, bool]:
    """(domaines à afficher avec une colonne « pourcentage », compatibilité moyenne ?).

    classement : sortie de meilleurs_domaines(..., n=len(domaines)) (colonne score, domaines > 0, triés).
    Tous les domaines ≥ SEUIL_DOMAINE, du plus haut au plus bas ; s'il n'y en a aucun : les 3 meilleurs
    et True (afficher MESSAGE_MOYEN).
    """
    if classement.empty:
        return classement.assign(pourcentage=pd.Series(dtype=int)), False
    df = classement.copy()
    df["pourcentage"] = [pourcentage_domaine(s, c) for s, c in zip(df["score"], df["codes_riasec"])]
    df = df.sort_values(["pourcentage", "score"], ascending=False, kind="stable")
    hauts = df[df["pourcentage"] >= SEUIL_DOMAINE]
    if hauts.empty:
        return df.head(NB_DOMAINES_SECOURS), True
    return hauts, False


def pourcentages_metiers(metiers: list[dict], part_domaine: int | None) -> list[dict]:
    """Ajoute « pourcentage » à chaque métier (sortie de classer) et les trie du plus haut au plus bas.

    Les métiers du domaine secondaire restent sous ceux du domaine principal (règle de classer).
    """
    part = PART_DOMAINE_INCONNUE if part_domaine is None else part_domaine
    meilleur = max([m.get("score", 0) for m in metiers if m.get("score", 0) > 0] or [0])
    resultat = []
    for m in metiers:
        ratio = max(-1.0, min(1.0, m.get("score", 0) / meilleur)) if meilleur else 0.0
        resultat.append({**m, "pourcentage": _borner(part * (0.75 + 0.25 * ratio))})
    resultat.sort(key=lambda m: (bool(m.get("secondaire")), -m["pourcentage"], -m.get("score", 0)))
    return resultat
