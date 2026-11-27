"""Page « Bientôt disponible » pour les écrans pas encore faits — propriétaire : Pablo."""

import streamlit as st

from app.navigation import TITRES, aller_a, voisin


def ecran_bientot():
    ecran = st.session_state.get("ecran")
    st.title(TITRES.get(ecran, "Bientôt disponible"))
    with st.container(border=True):
        st.markdown("### 🚧 Bientôt disponible")
        st.write("Cet écran est en cours de construction. En attendant, tu peux affiner ton profil "
                 "avec les questionnaires du menu à gauche.")
    precedent, suivant = voisin(ecran, -1), voisin(ecran, +1)
    col_retour, col_suivant = st.columns(2)
    if precedent and col_retour.button(f"← {TITRES[precedent]}", use_container_width=True):
        aller_a(precedent)
    if suivant and col_suivant.button(f"{TITRES[suivant]} →", use_container_width=True):
        aller_a(suivant)
