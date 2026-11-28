"""QCM général (avant le swipe) et bloc « Lieu » (écran des formations) — propriétaire : Pablo.

QCM : une question par écran, barre de progression, Précédent / Suivant.
Modifs Charles : le QCM continue le quiz de présentation (un seul questionnaire, numérotation continue,
app/questionnaire_continu.py) ; toutes ses questions sont obligatoires (app/obligatoire.py), affichées
en grandes cartes (app/choix_cartes.py), sans phrase d'aide. Le bloc « Lieu » ne change pas (facultatif).
Chaque réponse va dans st.session_state[<clé>] (engine/questionnaires/general.py et lieu.py),
même quand le widget n'est plus affiché. Préférences déclarées, pas un test psychologique.
"""

import streamlit as st

from app.choix_cartes import choix_cartes
from app.navigation import aller_a
from app.obligatoire import MESSAGE_REPONSE, champ_autre, reponse_question_valide
from app.questionnaire_continu import entete, nb_presentation, pied, titre_question
from app.style import carte
from engine.questionnaires import general, lieu, toutes_les_cles
from engine.questionnaires.commun import CHOIX, LISTE, MULTI, valeur
from engine.questionnaires.geographie import phrase_departement

CLE_INDEX = "qcm_index"
PREFIXE_WIDGET = "w_q_"
# Questions du QCM affichées en grandes cartes (toutes) : mêmes clés, mêmes valeurs qu'avec radio / pastilles.
QUESTIONS_EN_CARTES = {q["cle"] for q in general.QUESTIONS}


def effacer_reponses_questionnaires():
    """Pour « Recommencer » : réponses, widgets et position dans le QCM."""
    for cle in toutes_les_cles():
        st.session_state.pop(cle, None)
    for cle in [c for c in st.session_state if str(c).startswith(PREFIXE_WIDGET)]:
        del st.session_state[cle]
    for cle in (CLE_INDEX, "qcm_fini"):
        st.session_state.pop(cle, None)


# --- Widgets : la valeur est gardée dans st.session_state[cle] même quand le widget disparaît ---

def _preremplir(cle_widget, valeur_enregistree):
    """Remet la réponse enregistrée dans le widget. Renvoie True si le widget a une valeur."""
    if cle_widget not in st.session_state and valeur_enregistree is not None:
        st.session_state[cle_widget] = valeur_enregistree
    return cle_widget in st.session_state


def widget_question(q, titre=True):
    cle, wk = q["cle"], f"{PREFIXE_WIDGET}{q['cle']}"
    enregistre = st.session_state.get(cle)
    options = q["options"]
    if titre:
        titre_question(q["texte"])
    visibilite = "collapsed" if titre else "visible"
    if q["type"] in (CHOIX, LISTE):
        if enregistre not in options:
            enregistre = None
        extra = {} if _preremplir(wk, enregistre) else {"index": None}
        if q["type"] == CHOIX and cle in QUESTIONS_EN_CARTES:
            v = choix_cartes(cle, options, prefixe_boutons=PREFIXE_WIDGET)
        elif q["type"] == CHOIX:
            v = st.radio(q["texte"], options, key=wk, label_visibility=visibilite, **extra)
        else:
            v = st.selectbox(q["texte"], options, key=wk, label_visibility=visibilite,
                             placeholder="Tape pour chercher…", **extra)
    elif q["type"] == MULTI and cle in QUESTIONS_EN_CARTES:
        v = choix_cartes(cle, options, multiple=True, prefixe_boutons=PREFIXE_WIDGET)
        v = [o for o in (v or []) if o in options]
    elif q["type"] == MULTI:
        _preremplir(wk, [o for o in (enregistre or []) if o in options])
        v = st.pills(q["texte"], options, key=wk, selection_mode="multi", label_visibility=visibilite)
        st.caption("Plusieurs choix possibles.")
        v = list(v or [])
    else:  # texte libre (aucune question du QCM aujourd'hui)
        _preremplir(wk, enregistre or "")
        v = st.text_input(q["texte"], key=wk, label_visibility=visibilite, max_chars=150)
    st.session_state[cle] = v


def _effacer(q):
    st.session_state.pop(q["cle"], None)
    st.session_state.pop(f"{PREFIXE_WIDGET}{q['cle']}", None)


# --- QCM général -------------------------------------------------------------------------------

def _aller(index):
    st.session_state[CLE_INDEX] = index
    st.rerun()


def _vers_le_swipe():
    st.session_state["qcm_fini"] = True
    aller_a("quiz")


def ecran_qcm():
    questions = general.QUESTIONS
    n = len(questions)
    index = min(max(st.session_state.get(CLE_INDEX, 0), 0), n - 1)
    # Suite du quiz de présentation : même titre, numérotation continue (Charles).
    deja = nb_presentation((st.session_state.get("profil") or {}).get("situation"))
    entete(deja + index + 1, deja + n)
    q = questions[index]
    with carte("question"):
        widget_question(q)
        autre = champ_autre(q, PREFIXE_WIDGET)

    repondu = reponse_question_valide(q, st.session_state.get(q["cle"]), autre)
    derniere = index == n - 1
    precedent, suivant = pied(repondu, MESSAGE_REPONSE)
    if precedent:
        if index == 0:
            aller_a("presentation")
        _aller(index - 1)
    if suivant:
        if derniere:
            _vers_le_swipe()
        _aller(index + 1)


# --- Bloc « Lieu » -----------------------------------------------------------------------------

MESSAGE_LIEU = "Indique ta localisation pour voir les écoles près de chez toi"


def bloc_lieu():
    """Formulaire repliable « Où veux-tu étudier ? » ; ouvert tant que le département est vide."""
    rempli = lieu.lieu_rempli(st.session_state)
    with st.expander(f"📍 {lieu.TITRE} (facultatif)", expanded=not rempli):
        st.caption(lieu.OBJECTIF)
        for q in lieu.QUESTIONS:
            widget_question(q, titre=False)
        dep = valeur(st.session_state, "geo_departement")
        if dep:
            phrase = phrase_departement(dep)
            if phrase:
                st.caption(phrase)
        st.caption("Règles de tri : HYPOTHÈSE de l'équipe. Départements : Parcoursup 2025 (RÉEL).")
    return lieu.lieu_rempli(st.session_state)
