"""Écran générique des 5 questionnaires « Affiner mon profil » — propriétaire : Pablo.

Une question par écran, barre de progression, Précédent / Passer / Suivant / Terminer plus tard,
puis un résumé « Ce qu'on retient de toi ». Chaque réponse va dans st.session_state[<clé>].
"""

import streamlit as st

from engine.affiner import A_FAIRE, COMMENCE, TERMINE, statut_section
from engine.questionnaires import QUESTIONNAIRES, reponses_depuis, toutes_les_cles
from engine.questionnaires.commun import CHOIX, DUREE, LISTE, MULTI, TEXTE, TEXTE_OU_RIEN


def _etat():
    return st.session_state.setdefault("sections_profil", {})


def _index():
    return st.session_state.setdefault("q_index", {})


def ouvrir_questionnaire(id_q):
    """Appelé depuis la barre latérale. Un questionnaire terminé s'ouvre sur son résumé."""
    etat = _etat()
    if statut_section(etat, id_q) == A_FAIRE:
        etat[id_q] = COMMENCE
    if statut_section(etat, id_q) == TERMINE:
        _index()[id_q] = len(QUESTIONNAIRES[id_q].QUESTIONS)
    st.session_state["rubrique"] = id_q
    st.session_state["ecran"] = "questionnaire"
    st.rerun()


def effacer_reponses_questionnaires():
    """Pour « Recommencer » : réponses, widgets et statuts."""
    for cle in toutes_les_cles():
        st.session_state.pop(cle, None)
    for cle in [c for c in st.session_state if str(c).startswith("w_q_")]:
        del st.session_state[cle]
    for cle in ("sections_profil", "q_index", "rubrique"):
        st.session_state.pop(cle, None)


# --- Widgets : la valeur est gardée dans st.session_state[cle] même quand le widget disparaît ---

def _preremplir(cle_widget, valeur):
    """Remet la réponse enregistrée dans le widget. Renvoie True si le widget a une valeur."""
    if cle_widget not in st.session_state and valeur is not None:
        st.session_state[cle_widget] = valeur
    return cle_widget in st.session_state


def _widget(q):
    cle, wk = q["cle"], f"w_q_{q['cle']}"
    enregistre = st.session_state.get(cle)
    st.markdown(f"### {q['texte']}")
    options = q["options"]
    if q["type"] in (CHOIX, LISTE):
        if enregistre not in options:
            enregistre = None
        extra = {} if _preremplir(wk, enregistre) else {"index": None}
        if q["type"] == CHOIX:
            v = st.radio(q["texte"], options, key=wk, label_visibility="collapsed", **extra)
        else:
            v = st.selectbox(q["texte"], options, key=wk, label_visibility="collapsed",
                             placeholder="Tape pour chercher…", **extra)
    elif q["type"] == MULTI:
        deja = [o for o in (enregistre or []) if o in options]
        _preremplir(wk, deja)
        if q.get("max"):
            v = st.multiselect(q["texte"], options, key=wk, label_visibility="collapsed",
                               max_selections=q["max"], placeholder="Choisis…")
        else:
            v = st.pills(q["texte"], options, key=wk, selection_mode="multi",
                         label_visibility="collapsed")
        st.caption("Plusieurs choix possibles." if not q.get("max") else f"{q['max']} choix au maximum.")
        v = list(v or [])
    elif q["type"] == TEXTE_OU_RIEN:
        rien = q["option_rien"]
        wk_rien = f"{wk}_rien"
        _preremplir(wk_rien, enregistre == rien)
        pas_idee = st.checkbox(rien, key=wk_rien)
        _preremplir(wk, "" if enregistre in (None, rien) else enregistre)
        t = st.text_input(q["texte"], key=wk, label_visibility="collapsed", max_chars=150,
                          disabled=pas_idee, placeholder="ex. infirmier, vétérinaire, game designer…")
        v = rien if pas_idee else t
    else:  # TEXTE
        _preremplir(wk, enregistre or "")
        v = st.text_input(q["texte"], key=wk, label_visibility="collapsed", max_chars=150,
                          placeholder="Quelques mots suffisent (facultatif)")
    st.session_state[cle] = v


def _effacer(q):
    st.session_state.pop(q["cle"], None)
    for wk in (f"w_q_{q['cle']}", f"w_q_{q['cle']}_rien"):
        st.session_state.pop(wk, None)


def _aller(id_q, index):
    _index()[id_q] = index
    if index >= len(QUESTIONNAIRES[id_q].QUESTIONS):
        _etat()[id_q] = TERMINE
    st.rerun()


def _afficher_resume(module):
    resume = module.resume(reponses_depuis(st.session_state))
    with st.container(border=True):
        st.markdown("### ✅ Ce qu'on retient de toi")
        for ligne in resume["retient"]:
            st.markdown(f"- {ligne}")
        st.markdown("**Ce que ça change dans tes résultats**")
        for ligne in resume["change"]:
            st.markdown(f"- {ligne}")
        st.caption("Règles proposées par l'équipe (HYPOTHÈSE). Tes réponses restent sur ton appareil "
                   "et tu peux les modifier quand tu veux.")
    col1, col2, col3 = st.columns(3)
    if col1.button("← Revenir à mes pistes", type="primary", use_container_width=True):
        st.session_state["ecran"] = "resultat"
        st.rerun()
    if col2.button("✏️ Modifier mes réponses", use_container_width=True):
        _aller(module.ID, 0)
    if col3.button("✨ Voir mes opportunités", use_container_width=True):
        st.session_state["ecran"] = "opportunites"
        st.rerun()


def ecran_questionnaire():
    id_q = st.session_state.get("rubrique")
    module = QUESTIONNAIRES.get(id_q)
    if module is None:
        st.session_state["ecran"] = "resultat"
        st.rerun()
        return
    questions = module.QUESTIONS
    n = len(questions)
    index = min(_index().get(id_q, 0), n)

    st.title(module.TITRE)
    st.caption(f"⏱ {DUREE} · facultatif · {module.OBJECTIF}")

    if index >= n:
        st.progress(1.0, text="Terminé")
        _afficher_resume(module)
        return

    st.progress(index / n, text=f"Question {index + 1} / {n}")
    q = questions[index]
    with st.container(border=True):
        _widget(q)
        st.caption(f"💡 **Pourquoi on te demande ça ?** {q['pourquoi']}")

    derniere = index == n - 1
    col_prec, col_passer, col_suiv, col_plus_tard = st.columns(4)
    if col_prec.button("← Précédent", use_container_width=True, disabled=index == 0):
        _aller(id_q, index - 1)
    if col_passer.button("Passer", use_container_width=True):
        _effacer(q)
        _aller(id_q, index + 1)
    if col_suiv.button("Voir le résumé ✓" if derniere else "Suivant →", type="primary",
                       use_container_width=True):
        _aller(id_q, index + 1)
    if col_plus_tard.button("Terminer plus tard", use_container_width=True):
        _index()[id_q] = index
        st.session_state["ecran"] = "resultat"
        st.rerun()
    st.caption("Toutes les questions sont facultatives. On ne demande jamais ton nom, ton adresse "
               "ni les revenus de ta famille.")
