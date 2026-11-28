"""Durée d'études et métiers cités — propriétaire : Pablo.

ambition_duree n'est plus demandée directement : elle est déduite de remuneration_rapide
(engine/questionnaires/general.py). ambition_metiers n'est plus demandée (règle gardée pour
engine/affiner.criteres_filtrage).
"""

import re

from engine.questionnaires.commun import texte, valeur

PAS_IDEE = "Pas encore d'idée"
DUREE_MAX = {"2 ans": 2, "3 ans": 3, "5 ans": 5}


def duree_max(reponses: dict):
    """Nombre d'années maximal envisagé, ou None (pas de filtre)."""
    return DUREE_MAX.get(valeur(reponses, "ambition_duree"))


def metiers_cites(reponses: dict) -> list:
    """« infirmier, vétérinaire ou pilote » → ["infirmier", "vétérinaire", "pilote"]."""
    t = texte(reponses, "ambition_metiers")
    if not t or t == PAS_IDEE:
        return []
    morceaux = re.split(r"[,;/\n]|\bet\b|\bou\b", t)
    return [m.strip(" .!?'\"") for m in morceaux if len(m.strip(" .!?'\"")) >= 3]
