"""Préférences de façon d'apprendre — propriétaire : Pablo.

Les questions sont dans engine/questionnaires/general.py (perso_pratique_theorie, perso_encadrement,
perso_seul_groupe). Ce ne sont que des préférences déclarées, pas un test psychologique.
Liens préférence → type de formation : HYPOTHÈSE de l'équipe.
"""

from engine.questionnaires.commun import valeur

PRATIQUE, THEORIE, MELANGE = "En faisant, avec du concret", "En comprenant la théorie", "Un mélange des deux"
ENCADRE, AUTONOME = "Être très encadré·e (petites classes, suivi)", "Être autonome"

# Préférence → types Parcoursup (colonne Fili) à mettre en avant. HYPOTHÈSE de l'équipe.
TYPES_PAR_REPONSE = {
    PRATIQUE: ["BTS", "BUT"],
    THEORIE: ["Licence", "CPGE"],
    ENCADRE: ["BTS", "BUT", "CPGE"],
    AUTONOME: ["Licence"],
}


def types_favorises(reponses: dict) -> list:
    """Types de formations (codes Fili) à mettre en avant ; [] si pas de préférence."""
    types = []
    for cle in ("perso_pratique_theorie", "perso_encadrement"):
        for t in TYPES_PAR_REPONSE.get(valeur(reponses, cle), []):
            if t not in types:
                types.append(t)
    return types
