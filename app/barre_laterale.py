"""Barre latérale = menu après le quiz — propriétaire : Pablo.

Mes pistes · les 5 questionnaires « Affiner mon profil » (statut à faire / commencé / terminé)
· Mes opportunités (dès qu'un questionnaire est terminé).
Réutilisable depuis n'importe quelle page : afficher_barre_laterale().
"""

import streamlit as st

from app.navigation import aller_a
from app.opportunites import un_questionnaire_termine
from app.questionnaire import ouvrir_questionnaire
from engine.affiner import A_FAIRE, COMMENCE, SECTIONS_PROFIL, TERMINE, statut_section
from engine.questionnaires.commun import DUREE

PASTILLES = {A_FAIRE: "⚪", COMMENCE: "🟡", TERMINE: "🟢"}


def afficher_barre_laterale():
    etat = st.session_state.setdefault("sections_profil", {})
    ecran = st.session_state.get("ecran")
    quiz_fini = st.session_state.get("quiz_fini", False)
    with st.sidebar:
        if st.button("🧭 Mes pistes", key="menu_pistes", use_container_width=True,
                     disabled=not quiz_fini, type="primary" if ecran == "resultat" else "secondary",
                     help=None if quiz_fini else "Disponible à la fin du quiz."):
            aller_a("resultat")

        st.header("Affiner mon profil (facultatif)")
        st.caption(f"5 questionnaires de {DUREE}, dans l'ordre que tu veux. Tout reste sur ton appareil.")
        for id_section, titre in SECTIONS_PROFIL.items():
            statut = statut_section(etat, id_section)
            actif = ecran == "questionnaire" and st.session_state.get("rubrique") == id_section
            if st.button(f"{PASTILLES[statut]} {titre}", key=f"rubrique_{id_section}",
                         help=f"{DUREE} · statut : {statut}", use_container_width=True,
                         type="primary" if actif else "secondary"):
                ouvrir_questionnaire(id_section)
        st.caption("⚪ à faire · 🟡 commencé · 🟢 terminé")

        st.divider()
        disponible = un_questionnaire_termine()
        if st.button("✨ Mes opportunités", key="menu_opportunites", use_container_width=True,
                     disabled=not disponible, type="primary" if ecran == "opportunites" else "secondary",
                     help=None if disponible else "Termine au moins un questionnaire pour les voir."):
            aller_a("opportunites")
        if not disponible:
            st.caption("Disponible après un questionnaire terminé.")
