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
        if st.button("Mes pistes", key="menu_pistes", use_container_width=True,
                     disabled=not pistes, type="primary" if ecran == "resultat" else "secondary",
                     help=None if pistes else "Disponible après le quiz de présentation."):
            aller_a("resultat")
        # « Mes opportunités » renommé « Mes aides financières » : écran aides (app/aides.py, Charles).
        if st.button("Mes aides financières", key="menu_opportunites", use_container_width=True,
                     disabled=not pistes, type="primary" if ecran == "aides" else "secondary",
                     help=None if pistes else "Disponible après le quiz de présentation."):
            aller_a("aides")
        # Bloc « Trouver les écoles près de chez moi » (app/lieu.py, Charles).
        from app.lieu import MESSAGE_BLOQUE, accessible, ouvrir_depuis_le_menu
        ouvert = accessible(st.session_state)  # quiz fini et au moins 10 cartes (Charles)
        if st.button("Trouver une école près de chez moi", key="menu_lieu", use_container_width=True,
                     disabled=not ouvert, type="primary" if ecran == "lieu" else "secondary",
                     help=None if ouvert else MESSAGE_BLOQUE):
            ouvrir_depuis_le_menu()
        if not ouvert:
            st.caption(MESSAGE_BLOQUE)
        st.caption("Tout reste sur ton appareil.")
