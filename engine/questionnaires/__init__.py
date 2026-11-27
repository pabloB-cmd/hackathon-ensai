"""Les 5 questionnaires facultatifs « Affiner mon profil » — propriétaire : Pablo.

Chaque réponse est stockée dans st.session_state sous la clé de la question
(ex. st.session_state["geo_departement"]) : l'explorateur de Charles les lit, ne pas renommer.
"""

from engine.questionnaires import ambitions, geographie, interets, personnalite, ressources

# Même ordre et mêmes identifiants que engine.affiner.SECTIONS_PROFIL.
QUESTIONNAIRES = {
    m.ID: m for m in (interets, geographie, ressources, personnalite, ambitions)
}


def toutes_les_cles() -> list:
    return [q["cle"] for m in QUESTIONNAIRES.values() for q in m.QUESTIONS]


def reponses_depuis(etat) -> dict:
    """Extrait les réponses aux questionnaires d'un dict ou de st.session_state."""
    return {cle: etat.get(cle) for cle in toutes_les_cles()}
