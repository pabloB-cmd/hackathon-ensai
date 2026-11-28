"""Barre latérale = menu — propriétaire : Pablo.

🧭 Mes pistes (après le quiz de présentation) · ✨ Mes opportunités (après le quiz de présentation).
Les anciens questionnaires « Affiner mon profil » et leur verrouillage à 10 cartes sont retirés :
le QCM général est maintenant dans le parcours, avant le swipe.
Réutilisable depuis n'importe quelle page : afficher_barre_laterale().
"""

import streamlit as st

from app.navigation import aller_a


def afficher_barre_laterale():
    ecran = st.session_state.get("ecran")
    pistes = st.session_state.get("quiz_fini", False) or st.session_state.get("presentation_finie", False)
    with st.sidebar:
        if st.button("🧭 Mes pistes", key="menu_pistes", use_container_width=True,
                     disabled=not pistes, type="primary" if ecran == "resultat" else "secondary",
                     help=None if pistes else "Disponible après le quiz de présentation."):
            aller_a("resultat")
        if st.button("✨ Mes opportunités", key="menu_opportunites", use_container_width=True,
                     disabled=not pistes, type="primary" if ecran == "opportunites" else "secondary",
                     help=None if pistes else "Disponible après le quiz de présentation."):
            aller_a("opportunites")
        # Bloc « Trouver les écoles près de chez moi » (app/lieu.py, Charles).
        if st.button("📍 Trouver les écoles près de chez moi", key="menu_lieu", use_container_width=True,
                     type="primary" if ecran == "lieu" else "secondary"):
            from app.lieu import ouvrir_depuis_le_menu
            ouvrir_depuis_le_menu()
        st.caption("Tout reste sur ton appareil.")
