"""Questions posées à l'élève — propriétaire : Pablo.

- general : questions 6 à 15 du quiz de départ (les questions 1 à 5 sont dans engine/demarrage.py) ;
- lieu : bloc « Lieu », facultatif, sur l'écran des formations (toutes ses questions obligatoires
  une fois commencé).
Les autres modules (interets, geographie, personnalite, ambitions) ne posent pas de questions :
ils gardent les constantes et règles utilisées par le moteur.

Chaque réponse est stockée dans st.session_state sous la clé de la question
(ex. st.session_state["geo_code_postal"]) : le moteur les lit, ne pas renommer.
"""

from engine.questionnaires import general, lieu

QUESTIONNAIRES = {m.ID: m for m in (general, lieu)}


def toutes_les_cles() -> list:
    """Clés demandées à l'élève (questions 6 à 15 avec famille_boursier, puis bloc Lieu)."""
    return [q["cle"] for q in general.QUESTIONS + general.COMPLEMENTS + lieu.QUESTIONS]


def reponses_depuis(etat) -> dict:
    """Réponses d'un dict ou de st.session_state, plus les clés du moteur qu'on en déduit :
    remuneration_rapide → ambition_duree / famille_travailler (general.reponses_derivees) ;
    bloc Lieu complet → geo_departement (lieu.reponses_moteur ; incomplet → aucune clé de lieu).

    Un dict qui donne directement geo_departement sans code postal (tests du moteur) le garde tel quel ;
    l'appli, elle, ne stocke jamais geo_departement.
    """
    etat = etat or {}
    reponses = {cle: etat.get(cle) for cle in toutes_les_cles()}
    reponses.update(general.reponses_derivees(reponses))
    if etat.get("geo_departement") and not etat.get(lieu.CLE_CODE_POSTAL):
        reponses["geo_departement"] = etat.get("geo_departement")
    else:
        reponses.update(lieu.reponses_moteur(etat))
    return reponses
