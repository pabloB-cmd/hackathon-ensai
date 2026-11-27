"""Barre latérale = menu après le quiz — propriétaire : Pablo.

Mes pistes · les 5 questionnaires « Affiner mon profil » (statut à faire / commencé / terminé)
· Mes opportunités (dès qu'un questionnaire est terminé).
Questionnaires et opportunités verrouillés 🔒 tant que la présentation n'est pas finie
et que moins de 10 cartes ont été répondues (un ⏭ compte pour 0,5 : engine.profil.cartes_comptees).
Réutilisable depuis n'importe quelle page : afficher_barre_laterale().
"""

import streamlit as st

from app.navigation import aller_a
from app.opportunites import un_questionnaire_termine
from app.questionnaire import ouvrir_questionnaire
from engine.affiner import A_FAIRE, COMMENCE, SECTIONS_PROFIL, TERMINE, statut_section
from engine.profil import cartes_comptees, menu_debloque
from engine.questionnaires.commun import DUREE

PASTILLES = {A_FAIRE: "⚪", COMMENCE: "🟡", TERMINE: "🟢"}
MESSAGE_VERROU = "Termine le quiz de présentation et swipe au moins 10 cartes pour débloquer"


def menu_verrouille() -> bool:
    return not menu_debloque(st.session_state.get("presentation_finie", False),
                             cartes_comptees(st.session_state.get("reponses", {})))


def afficher_barre_laterale():
    etat = st.session_state.setdefault("sections_profil", {})
    ecran = st.session_state.get("ecran")
    pistes = st.session_state.get("quiz_fini", False) or st.session_state.get("presentation_finie", False)
    verrou = menu_verrouille()
    with st.sidebar:
        if st.button("🧭 Mes pistes", key="menu_pistes", use_container_width=True,
                     disabled=not pistes, type="primary" if ecran == "resultat" else "secondary",
                     help=None if pistes else "Disponible après le quiz de présentation."):
            aller_a("resultat")

        st.header("Affiner mon profil (facultatif)")
        if verrou:
            st.caption(f"🔒 {MESSAGE_VERROU}.")
        else:
            st.caption(f"5 questionnaires de {DUREE}, dans l'ordre que tu veux. Tout reste sur ton appareil.")
        for id_section, titre in SECTIONS_PROFIL.items():
            statut = statut_section(etat, id_section)
            actif = ecran == "questionnaire" and st.session_state.get("rubrique") == id_section
            pastille = "🔒" if verrou else PASTILLES[statut]
            if st.button(f"{pastille} {titre}", key=f"rubrique_{id_section}",
                         help=MESSAGE_VERROU if verrou else f"{DUREE} · statut : {statut}",
                         use_container_width=True, disabled=verrou,
                         type="primary" if actif else "secondary"):
                ouvrir_questionnaire(id_section)
        if not verrou:
            st.caption("⚪ à faire · 🟡 commencé · 🟢 terminé")

        st.divider()
        if verrou:
            st.button("🔒 Mes opportunités", key="menu_opportunites", use_container_width=True,
                      disabled=True, help=MESSAGE_VERROU)
            st.caption(f"🔒 {MESSAGE_VERROU}.")
            return
        disponible = un_questionnaire_termine()
        if st.button("✨ Mes opportunités", key="menu_opportunites", use_container_width=True,
                     disabled=not disponible, type="primary" if ecran == "opportunites" else "secondary",
                     help=None if disponible else "Termine au moins un questionnaire pour les voir."):
            aller_a("opportunites")
        if not disponible:
            st.caption("Disponible après un questionnaire terminé.")
