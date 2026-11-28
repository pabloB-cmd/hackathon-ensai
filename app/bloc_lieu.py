"""Bloc « Lieu » (écran des formations) — propriétaire : Pablo.

Facultatif ; une fois commencé, toutes ses questions sont obligatoires : tant qu'il n'est pas complet,
aucune réponse de lieu n'est utilisée et les établissements restent cachés (engine/questionnaires/lieu.py).
Code postal + commune (arrondissement pour Paris, Lyon, Marseille) : jamais d'adresse.
Réponses dans st.session_state["geo_*"] (clés inchangées, plus geo_code_postal et geo_commune).
"""

import streamlit as st

from app.quiz_depart import cartes_choix
from engine import distance
from engine.questionnaires import lieu
from engine.questionnaires.commun import valeur
from engine.questionnaires.geographie import phrase_departement

MESSAGE_LIEU = "Indique ta localisation pour voir les écoles près de chez toi"
PREFIXE = "w_lieu_"


def _effacer_lieu():
    for cle in lieu.CLES:
        st.session_state.pop(cle, None)
    for cle in [c for c in st.session_state if str(c).startswith((PREFIXE, "choix_geo_"))]:
        del st.session_state[cle]


def _code_postal():
    cle = PREFIXE + lieu.CLE_CODE_POSTAL
    if cle not in st.session_state:
        st.session_state[cle] = st.session_state.get(lieu.CLE_CODE_POSTAL) or ""
    avant = st.session_state.get(lieu.CLE_CODE_POSTAL)
    cp = st.text_input("Ton code postal", key=cle, max_chars=5, placeholder="ex. 35000").strip()
    st.session_state[lieu.CLE_CODE_POSTAL] = cp
    if cp != (avant or ""):  # nouveau code postal : la commune repart de zéro (ou l'arrondissement)
        st.session_state.pop(lieu.CLE_COMMUNE, None)
        st.session_state.pop(PREFIXE + lieu.CLE_COMMUNE, None)
        propose = distance.commune_proposee(cp)
        if propose:
            st.session_state[lieu.CLE_COMMUNE] = propose
    erreur = distance.erreur_code_postal(cp)
    if erreur:
        st.error(erreur)
    return None if erreur or not cp else distance.departement_du_code_postal(cp)


def _commune(dep):
    communes = distance.communes_du_departement(dep)
    cle = PREFIXE + lieu.CLE_COMMUNE
    enregistree = st.session_state.get(lieu.CLE_COMMUNE)
    if cle not in st.session_state:
        st.session_state[cle] = enregistree if enregistree in communes else None
    commune = st.selectbox("Ta commune (ou ton arrondissement)", communes, key=cle,
                           placeholder="Choisis ta commune…")
    st.session_state[lieu.CLE_COMMUNE] = commune
    st.caption(f"Département : {dep}. Communes où Parcoursup 2025 recense au moins une formation (RÉEL). "
               "Si la tienne n'y est pas, on part du centre du département.")


def _choix(q):
    st.markdown(f'<p class="question-sous-titre">{q["texte"]}</p>', unsafe_allow_html=True)
    clic = cartes_choix(q["cle"], q["options"], st.session_state.get(q["cle"]), colonnes=len(q["options"]))
    if clic:
        st.session_state[q["cle"]] = clic
        st.rerun()


def bloc_lieu():
    """Formulaire repliable « Où veux-tu étudier ? ». Renvoie True si le bloc est complet."""
    complet = lieu.bloc_complet(st.session_state)
    with st.expander(f"📍 {lieu.TITRE} (facultatif)", expanded=not complet):
        st.caption(lieu.OBJECTIF + " Une fois commencé, réponds à toutes les questions.")
        dep = _code_postal()
        if dep:
            _commune(dep)
            phrase = phrase_departement(dep)
            if phrase:
                st.caption(phrase)
        for q in lieu.QUESTIONS[2:]:
            _choix(q)
        st.caption(lieu.ETIQUETTE_KM + ". " + distance.ETIQUETTE_DISTANCE + ".")
        manquent = lieu.manquantes(st.session_state)
        if lieu.bloc_commence(st.session_state) and manquent:
            st.warning("Termine le bloc pour voir les écoles : " + ", ".join(
                f"« {q['texte']} »" for q in manquent) + ".")
        elif not manquent:
            commune = valeur(st.session_state, lieu.CLE_COMMUNE)
            st.success(f"📍 Localisation enregistrée : {commune} ({lieu.departement(st.session_state)}).")
        if lieu.bloc_commence(st.session_state) and st.button("Effacer ma localisation", key="effacer_lieu"):
            _effacer_lieu()
            st.rerun()
    return lieu.bloc_complet(st.session_state)
