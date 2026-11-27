"""Mise en forme commune (CSS injecté) — propriétaire : Pablo.

Tout est hors ligne : aucune police, image ni feuille de style externe.
"""

import streamlit as st

# Présentation seulement (pas une donnée) : emoji de repli si la colonne « emoji » de domaines.csv est vide.
EMOJIS_DOMAINES = {
    "donnees_chiffres": "📊", "sante": "🩺", "droit_politique": "⚖️", "commerce_gestion": "💼",
    "ingenierie_industrie": "⚙️", "social_education": "🤝", "arts_design_communication": "🎨",
}


def emoji_domaine(domaine) -> str:
    """Emoji d'un domaine (ligne de domaines.csv) : colonne « emoji », sinon repli, sinon 🧭."""
    return str(domaine.get("emoji") or "").strip() or EMOJIS_DOMAINES.get(domaine.get("id"), "🧭")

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

/* Page d'accueil */
.titre-accueil { font-size: 4rem; font-weight: 900; line-height: 1.1; color: #1B2430; }
.accroche-accueil { font-size: 1.4rem; color: #4A5868; margin: 0.4rem 0 1.2rem 0; }
.banniere-degrade {
    height: 180px; border-radius: 16px; margin-bottom: 1rem;
    background: linear-gradient(120deg, #2E6FD8 0%, #6FA8F5 50%, #A8E0D1 100%);
}
.carte-accueil { min-height: 150px; }
.emoji-carte { font-size: 2.4rem; line-height: 1.2; }
.nom-carte { font-size: 1.1rem; font-weight: 800; margin: 0.3rem 0; }
.desc-carte { font-size: 0.9rem; color: #4A5868; }
.st-key-commencer button { font-size: 1.4rem !important; padding: 0.8rem 0 !important; border-radius: 14px; }
.st-key-commencer button p { font-size: 1.4rem !important; font-weight: 800; }
</style>
"""


def appliquer_style():
    st.markdown(CSS, unsafe_allow_html=True)
