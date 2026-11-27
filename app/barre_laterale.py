"""Barre latérale « Affiner mon profil (facultatif) » — propriétaire : Pablo.

Réutilisable depuis n'importe quelle page : afficher_barre_laterale().
Un clic sur une rubrique ouvre l'écran « bientot » de app/main.py.
"""

import streamlit as st

from engine.affiner import A_FAIRE, COMMENCE, SECTIONS_PROFIL, TERMINE, statut_section

PASTILLES = {A_FAIRE: "⚪", COMMENCE: "🟡", TERMINE: "🟢"}


def afficher_barre_laterale():
    etat = st.session_state.setdefault("sections_profil", {})
    with st.sidebar:
        st.header("Affiner mon profil (facultatif)")
        st.caption("Pour préciser tes pistes. Tout reste sur ton appareil.")
        for id_section, titre in SECTIONS_PROFIL.items():
            statut = statut_section(etat, id_section)
            if st.button(f"{PASTILLES[statut]} {titre}", key=f"rubrique_{id_section}",
                         help=f"Statut : {statut}", use_container_width=True):
                st.session_state["rubrique"] = id_section
                st.session_state["ecran"] = "bientot"
                st.rerun()
        st.caption("⚪ à faire · 🟡 commencé · 🟢 terminé")
