"""Bloc « Trouver une école près de chez moi » — propriétaire : Charles.

Sur la page d'une formation (sous les infos) et via le bouton de la barre latérale.
Questions de engine/questionnaires/lieu.py (mêmes clés session_state : geo_departement, geo_rester_parents,
geo_autre_region, geo_temps_trajet_max, geo_equivalent_ailleurs). Jamais d'adresse : seulement le
département (la base des codes postaux de La Poste n'a pas de coordonnées GPS, donc pas de distance).
Facultatif, mais une fois commencé, toutes les questions sont obligatoires.
"""

import streamlit as st

from app.choix_cartes import choix_cartes
from app.obligatoire import reponse_question_valide
from app.qcm import PREFIXE_WIDGET, widget_question
from engine.questionnaires import lieu
from engine.questionnaires.commun import LISTE

TITRE_BLOC = "Trouver une école près de chez moi"
MESSAGE_INCOMPLET = "Réponds à toutes les questions pour voir les écoles près de chez toi."
CLE_OUVRIR = "ouvrir_lieu"
MESSAGE_REMPLIR = "Remplis « Trouver une école près de chez moi » pour voir les établissements"


def lieu_commence(etat) -> bool:
    return any(etat.get(q["cle"]) for q in lieu.QUESTIONS)


def lieu_complet(etat) -> bool:
    return all(reponse_question_valide(q, etat.get(q["cle"])) for q in lieu.QUESTIONS)


def bloc_trouver_ecoles(ouvert=False) -> bool:
    """Affiche le bloc ; renvoie True quand toutes les questions ont une réponse."""
    complet = lieu_complet(st.session_state)
    with st.expander(TITRE_BLOC, expanded=ouvert or not complet):
        st.caption("Facultatif. On ne demande jamais ton adresse : seulement ton département.")
        for q in lieu.QUESTIONS:
            if q["type"] == LISTE:  # département : liste avec recherche
                widget_question(q, titre=False)
            else:
                st.markdown(f"**{q['texte']}**")
                choix_cartes(q["cle"], q["options"], prefixe_boutons=PREFIXE_WIDGET)
        complet = lieu_complet(st.session_state)
        if lieu_commence(st.session_state) and not complet:
            st.info(MESSAGE_INCOMPLET)
    return complet


def ecran_lieu():
    """Écran ouvert par la barre latérale quand aucune formation n'est choisie : le bloc seul."""
    from app.navigation import aller_a

    st.title(TITRE_BLOC)
    if bloc_trouver_ecoles(ouvert=True):
        formation = st.session_state.get("formation_choisie")
        if formation:
            if st.button(f"Voir les établissements : {formation}", type="primary"):
                aller_a("etablissements")
        else:
            st.success("C'est noté. Choisis une formation (Mes pistes, un métier, une formation) "
                       "pour voir les écoles les plus proches.")
            if st.button("Mes pistes", type="primary"):
                aller_a("resultat")


def ouvrir_depuis_le_menu():
    """Bouton de la barre latérale : la page de la formation choisie (bloc ouvert), sinon l'écran du bloc."""
    from app.navigation import aller_a

    aller_a("lieu")
