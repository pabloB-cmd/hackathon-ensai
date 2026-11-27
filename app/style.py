"""Mise en forme commune (CSS injecté) — propriétaire : Pablo.

Tout est hors ligne : aucune police, image ni feuille de style externe.
"""

import streamlit as st

CSS = """
<style>
h1 { font-size: 2.6rem !important; font-weight: 800 !important; }
h2 { font-size: 2.0rem !important; font-weight: 700 !important; }
h3 { font-size: 1.5rem !important; font-weight: 700 !important; }

/* Conteneurs à bordure (st.container(border=True)) : cartes arrondies avec ombre */
div[data-testid="stVerticalBlockBorderWrapper"] {
    border-radius: 16px !important;
    background: #FFFFFF;
    box-shadow: 0 4px 14px rgba(27, 36, 48, 0.08);
    border: 1px solid #E1E8F2 !important;
}

/* Boutons un peu plus doux */
.stButton > button { border-radius: 10px; }

/* Page résultats */
.grand-domaine { font-size: 2.1rem; font-weight: 800; line-height: 1.2; margin: 0.3rem 0; }
.emoji-domaine { font-size: 3.2rem; line-height: 1; }
.rang {
    display: inline-block; padding: 0.15rem 0.7rem; border-radius: 999px;
    background: #2E6FD8; color: #FFFFFF; font-weight: 700; font-size: 0.95rem;
}
.badge-hypothese {
    display: inline-block; padding: 0.05rem 0.5rem; border-radius: 6px;
    background: #FFF2CC; color: #7A5B00; font-weight: 700; font-size: 0.75rem;
}
</style>
"""


def appliquer_style():
    st.markdown(CSS, unsafe_allow_html=True)
