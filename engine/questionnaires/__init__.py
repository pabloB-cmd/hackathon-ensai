"""Questions posées à l'élève — propriétaire : Pablo.

- general : QCM général, après le quiz de présentation et avant le swipe ;
- lieu : bloc « Lieu », facultatif, sur l'écran des formations.
Les autres modules (interets, geographie, personnalite, ambitions) ne posent plus de questions :
ils gardent les constantes et règles utilisées par le moteur.

Chaque réponse est stockée dans st.session_state sous la clé de la question
(ex. st.session_state["geo_departement"]) : le moteur les lit, ne pas renommer.
"""

from engine.questionnaires import general, lieu

QUESTIONNAIRES = {m.ID: m for m in (general, lieu)}


def toutes_les_cles() -> list:
    return [q["cle"] for m in QUESTIONNAIRES.values() for q in m.QUESTIONS]


def reponses_depuis(etat) -> dict:
    """Réponses d'un dict ou de st.session_state, plus les clés du moteur qu'on en déduit
    (remuneration_rapide → ambition_duree / famille_travailler, voir general.reponses_derivees)."""
    etat = etat or {}
    reponses = {cle: etat.get(cle) for cle in toutes_les_cles()}
    reponses.update(general.reponses_derivees(reponses))
    return reponses
