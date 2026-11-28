"""Mise en forme commune (CSS injecté) — propriétaire : Pablo (refonte visuelle : Charles).

Tout est hors ligne : les polices sont servies depuis app/static/fonts (voir .streamlit/config.toml),
aucune image ni feuille de style externe. Couleurs : clair et sombre (prefers-color-scheme),
contraste texte/fond ≥ 4,5:1. Animations coupées si prefers-reduced-motion.
"""

import html
import re

import streamlit as st

# Présentation seulement (pas une donnée) : emoji de repli si la colonne « emoji » de domaines.csv est vide.
EMOJIS_DOMAINES = {
    "donnees_chiffres": "📊", "sante": "🩺", "droit_politique": "⚖️", "commerce_gestion": "💼",
    "ingenierie_industrie": "⚙️", "social_education": "🤝", "arts_design_communication": "🎨",
}
COULEURS_ETIQUETTES = ("violet", "corail", "vert", "neutre")


def emoji_domaine(domaine) -> str:
    """Emoji d'un domaine (ligne de domaines.csv) : colonne « emoji », sinon repli, sinon 🧭."""
    return str(domaine.get("emoji") or "").strip() or EMOJIS_DOMAINES.get(domaine.get("id"), "🧭")


def echapper(texte) -> str:
    return html.escape(str(texte or ""))


def etiquettes(elements) -> str:
    """HTML de petites étiquettes colorées : [(texte, couleur), …] ; couleur parmi COULEURS_ETIQUETTES."""
    morceaux = [f'<span class="etiquette etiquette-{c if c in COULEURS_ETIQUETTES else "neutre"}">'
                f"{echapper(t)}</span>" for t, c in elements if str(t or "").strip()]
    return f'<div class="etiquettes">{"".join(morceaux)}</div>' if morceaux else ""


def carte(cle, survol=False):
    """Conteneur « carte » (fond, coins arrondis, ombre légère). survol=True : élévation au survol."""
    propre = re.sub(r"[^0-9A-Za-z_-]", "_", str(cle))
    return st.container(border=True, key=f"{'cartelien' if survol else 'carte'}_{propre}")


def entete(titre, sous_titre=None, sur_titre=None):
    """Titre de page : petit sur-titre coloré, grand titre, phrase courte."""
    morceaux = []
    if sur_titre:
        morceaux.append(f'<div class="sur-titre">{echapper(sur_titre)}</div>')
    morceaux.append(f'<h1 class="titre-page">{echapper(titre)}</h1>')
    if sous_titre:
        morceaux.append(f'<p class="sous-titre">{echapper(sous_titre)}</p>')
    st.markdown("".join(morceaux), unsafe_allow_html=True)


CSS = """
<style>
:root {
    --primaire: #5B5BF0;
    --primaire-texte: #4141C8;
    --primaire-doux: #ECECFE;
    --accent: #FF7A59;
    --accent-texte: #A8361A;
    --accent-doux: #FFEDE7;
    --fond: #F7F7FB;
    --surface: #FFFFFF;
    --texte: #14141F;
    --texte-doux: #4B4B63;
    --bord: #E2E2EE;
    --ombre: 0 1px 2px rgba(20, 20, 31, 0.04), 0 4px 16px rgba(20, 20, 31, 0.06);
    --ombre-survol: 0 2px 4px rgba(20, 20, 31, 0.06), 0 12px 32px rgba(91, 91, 240, 0.16);
    --degrade-hero: linear-gradient(135deg, #ECECFE 0%, #F4F0FF 45%, #FFEDE7 100%);
    --vert-doux: #E3F7EC; --vert-texte: #17693F;
    --neutre-doux: #EFEFF5; --neutre-texte: #45455C;
    --verre: rgba(255, 255, 255, 0.45);
    --rayon: 20px;
}
@media (prefers-color-scheme: dark) {
    :root {
        --primaire-texte: #A5A5FF;
        --primaire-doux: #26264A;
        --accent-texte: #FFB59F;
        --accent-doux: #3A2219;
        --fond: #0F0F17;
        --surface: #1A1A26;
        --texte: #EDEDF5;
        --texte-doux: #A9A9C2;
        --bord: #2A2A3C;
        --ombre: 0 1px 2px rgba(0, 0, 0, 0.3), 0 4px 16px rgba(0, 0, 0, 0.25);
        --ombre-survol: 0 2px 4px rgba(0, 0, 0, 0.35), 0 12px 32px rgba(91, 91, 240, 0.28);
        --degrade-hero: linear-gradient(135deg, #1E1B3A 0%, #1A1A2C 50%, #2E1C1A 100%);
        --vert-doux: #15301F; --vert-texte: #8FE3B3;
        --neutre-doux: #24243A; --neutre-texte: #CFCFE0;
        --verre: rgba(255, 255, 255, 0.06);
    }
}

/* --- Chrome Streamlit : pas de Deploy, de menu ni de pied de page --- */
[data-testid="stAppDeployButton"], [data-testid="stMainMenu"], #MainMenu, footer,
[data-testid="stStatusWidget"], [data-testid="stDecoration"] { display: none !important; }
[data-testid="stHeader"] { background: transparent !important; }

/* --- Typographie --- */
h1, h2, h3, .titre-page, .titre-hero {
    font-family: 'Bricolage Grotesque', Inter, system-ui, sans-serif !important;
    letter-spacing: -0.02em;
}
h1 { font-size: 2.5rem !important; font-weight: 800 !important; line-height: 1.1 !important; }
h2 { font-size: 1.75rem !important; font-weight: 700 !important; }
h3 { font-size: 1.3rem !important; font-weight: 700 !important; }
.titre-page { font-size: 2.5rem; font-weight: 800; line-height: 1.1; margin: 0 0 8px 0; padding: 0; color: var(--texte); }
.sur-titre {
    display: inline-block; font-size: 0.8rem; font-weight: 700; letter-spacing: 0.08em; text-transform: uppercase;
    color: var(--primaire-texte); margin-bottom: 8px;
}
.sous-titre { font-size: 1.05rem; color: var(--texte-doux); margin: 0 0 16px 0; max-width: 60ch; }
.titre-section { font-size: 1.6rem; font-weight: 800; margin: 40px 0 16px 0; color: var(--texte);
    font-family: 'Bricolage Grotesque', Inter, system-ui, sans-serif; letter-spacing: -0.02em; }
[data-testid="stCaptionContainer"] { opacity: 1 !important; }
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] *:not(a) { color: var(--texte-doux) !important; }

/* --- Cartes (conteneurs à clé carte_* / cartelien_*) --- */
[class*="st-key-carte_"], [class*="st-key-cartelien_"] {
    background: var(--surface) !important;
    border: 1px solid var(--bord) !important;
    border-radius: var(--rayon) !important;
    box-shadow: var(--ombre);
    padding: 20px !important;
    height: 100%;
    animation: apparition 0.35s ease-out both;
}
[class*="st-key-cartelien_"] { transition: transform 0.18s ease, box-shadow 0.18s ease, border-color 0.18s ease; }
[class*="st-key-cartelien_"]:hover {
    transform: translateY(-3px); box-shadow: var(--ombre-survol); border-color: var(--primaire) !important;
}
/* Même hauteur pour les cartes d'une même ligne */
[data-testid="stHorizontalBlock"] { align-items: stretch; }
[data-testid="stColumn"] > [data-testid="stVerticalBlock"] { height: 100%; }
[data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [data-testid="stLayoutWrapper"] { flex: 1 1 auto; }
[class*="st-key-cartelien_"] .stButton { margin-top: auto; }

/* --- Boutons : zones cliquables d'au moins 44 px --- */
.stButton > button, .stLinkButton > a, [data-testid="stBaseButton-pills"] {
    min-height: 44px; border-radius: 12px; font-weight: 600;
    transition: transform 0.12s ease, box-shadow 0.12s ease, background-color 0.12s ease;
}
.stButton > button:hover { transform: translateY(-1px); }
.stButton > button:active { transform: scale(0.98); }
.stButton > button[kind="primary"] { box-shadow: 0 4px 14px rgba(91, 91, 240, 0.28); }
input, textarea, [data-baseweb="select"] > div { min-height: 44px; }

/* --- Barres de progression --- */
[data-testid="stProgress"] p { font-weight: 600; color: var(--texte-doux); }
[data-testid="stProgress"] [role="progressbar"] > div > div { height: 10px !important; border-radius: 999px !important; }
[data-testid="stProgress"] [role="progressbar"] > div > div > div {
    border-radius: 999px !important; background: linear-gradient(90deg, var(--primaire), var(--accent)) !important;
}

/* --- Étiquettes --- */
.etiquettes { display: flex; flex-wrap: wrap; gap: 8px; margin: 8px 0 12px 0; }
.etiquette {
    display: inline-flex; align-items: center; padding: 4px 10px; border-radius: 999px;
    font-size: 0.8rem; font-weight: 600; line-height: 1.3;
}
.etiquette-violet { background: var(--primaire-doux); color: var(--primaire-texte); }
.etiquette-corail { background: var(--accent-doux); color: var(--accent-texte); }
.etiquette-vert { background: var(--vert-doux); color: var(--vert-texte); }
.etiquette-neutre { background: var(--neutre-doux); color: var(--neutre-texte); }
.badge-hypothese {
    display: inline-block; padding: 2px 8px; border-radius: 999px;
    background: var(--accent-doux); color: var(--accent-texte); font-weight: 700; font-size: 0.72rem;
    letter-spacing: 0.04em; vertical-align: middle;
}
[data-testid="stMarkdownContainer"] p.titre-carte { font-family: 'Bricolage Grotesque', Inter, sans-serif; font-size: 1.1rem; font-weight: 700; line-height: 1.3; margin: 0; color: var(--texte); }

/* --- Résultats --- */
.grand-domaine { font-family: 'Bricolage Grotesque', Inter, sans-serif; font-size: 1.9rem; font-weight: 800;
    line-height: 1.15; margin: 8px 0; letter-spacing: -0.02em; }
.emoji-domaine { font-size: 3rem; line-height: 1; margin-top: 8px; }
.rang {
    display: inline-block; padding: 4px 12px; border-radius: 999px;
    background: var(--primaire); color: #FFFFFF; font-weight: 700; font-size: 0.9rem;
}

/* --- Quiz de cartes --- */
.st-key-carte_quiz { min-height: 200px; justify-content: center; padding: 32px !important; }
[data-testid="stMarkdownContainer"] p.texte-carte-quiz { font-family: 'Bricolage Grotesque', Inter, sans-serif;
    font-size: 1.75rem !important; font-weight: 700; line-height: 1.25; margin: 0; color: var(--texte); letter-spacing: -0.015em; }

/* --- Quiz de départ : une question par écran, style appli mobile (design de Charles généralisé) --- */
[class*="st-key-carte_etape_"] {
    max-width: 760px; margin: 0 auto; padding: 32px 28px !important; border-radius: 28px !important;
    animation: glissement 0.35s ease-out both;
}
.question-emoji { font-size: 2.6rem; line-height: 1; margin-bottom: 10px; }
.question-titre { font-family: 'Bricolage Grotesque', Inter, sans-serif; font-size: 1.7rem; font-weight: 800;
    line-height: 1.2; letter-spacing: -0.02em; margin: 0 0 6px 0; color: var(--texte); }
.question-aide { color: var(--texte-doux); font-size: 0.98rem; margin: 0 0 18px 0; }
.question-sous-titre { font-weight: 700; font-size: 1.05rem; margin: 18px 0 8px 0; color: var(--texte); }
/* Grandes cartes à choix unique (conteneurs choix_*) */
[class*="st-key-choix_"] [data-testid="stColumn"] > [data-testid="stVerticalBlock"] { gap: 14px; }
[class*="st-key-choix_"] .stButton > button {
    min-height: 76px; padding: 18px 20px; justify-content: flex-start; text-align: left; gap: 12px;
    border-radius: 18px; border: 2px solid var(--bord); background: var(--surface); color: var(--texte);
    box-shadow: var(--ombre);
}
[class*="st-key-choix_"] .stButton > button p { font-size: 1.1rem !important; font-weight: 650; text-align: left; }
[class*="st-key-choix_"] .stButton > button [data-testid="stIconEmoji"] { font-size: 1.6rem; }
[class*="st-key-choix_"] .stButton > button:hover { border-color: var(--primaire); transform: translateY(-2px); }
[class*="st-key-choix_"] .stButton > button[kind="primary"] {
    border-color: var(--primaire); background: var(--primaire-doux); color: var(--primaire-texte);
    box-shadow: 0 0 0 4px rgba(91, 91, 240, 0.18);
}
[class*="st-key-choix_"] .stButton > button[kind="primary"]::after {
    content: "✓"; margin-left: auto; font-weight: 800; font-size: 1.2rem; color: var(--primaire-texte);
}
/* Chips cliquables (st.pills, conteneurs chips_*) */
[class*="st-key-chips_"] [data-testid="stButtonGroup"] > div { gap: 10px; flex-wrap: wrap; }
[class*="st-key-chips_"] [data-testid^="stBaseButton-pills"] {
    min-height: 46px; padding: 8px 16px; border-radius: 999px; border: 2px solid var(--bord);
    background: var(--surface); font-size: 1rem; transition: transform 0.12s ease, border-color 0.12s ease;
}
[class*="st-key-chips_"] [data-testid^="stBaseButton-pills"]:hover { border-color: var(--primaire); transform: translateY(-1px); }
[class*="st-key-chips_"] [data-testid="stBaseButton-pillsActive"] {
    border-color: var(--primaire); background: var(--primaire-doux); color: var(--primaire-texte);
    box-shadow: 0 0 0 3px rgba(91, 91, 240, 0.18); font-weight: 700;
}
.st-key-continuer button { min-height: 52px; }
@keyframes glissement { from { opacity: 0; transform: translateX(24px); } to { opacity: 1; transform: none; } }

/* --- Compatibilité (domaines, métiers) --- */
.pourcentage-domaine { font-family: 'Bricolage Grotesque', Inter, sans-serif; font-size: 2.4rem; font-weight: 800;
    color: var(--primaire-texte); line-height: 1; margin-top: 8px; }
.pourcentage-legende { font-size: 0.8rem; color: var(--texte-doux); }
.badge-pourcentage { display: flex; flex-direction: column; align-items: center; justify-content: center;
    background: var(--primaire-doux); color: var(--primaire-texte); border-radius: 16px; padding: 10px 6px; }
.badge-pourcentage span { font-family: 'Bricolage Grotesque', Inter, sans-serif; font-size: 1.5rem; font-weight: 800; line-height: 1.1; }
.badge-pourcentage small { font-size: 0.72rem; font-weight: 600; }
[class*="st-key-cartelien_metier_"] { margin-bottom: 4px; }

/* --- Accueil : bandeau --- */
.st-key-hero {
    position: relative; overflow: hidden; background: var(--degrade-hero);
    border-radius: 28px; padding: 48px 40px !important; border: 1px solid var(--bord);
    animation: apparition 0.4s ease-out both;
}
.st-key-hero::after {  /* élément décoratif en verre */
    content: ""; position: absolute; width: 260px; height: 260px; right: -60px; top: -60px;
    border-radius: 72px; transform: rotate(18deg);
    background: var(--verre); border: 1px solid rgba(255, 255, 255, 0.5);
    backdrop-filter: blur(16px); -webkit-backdrop-filter: blur(16px);
    box-shadow: inset 0 0 0 1px rgba(91, 91, 240, 0.08), 0 24px 48px rgba(91, 91, 240, 0.12);
    pointer-events: none;
}
.st-key-hero::before {
    content: ""; position: absolute; width: 220px; height: 220px; right: 120px; top: 80px; border-radius: 50%;
    background: radial-gradient(circle, rgba(255, 122, 89, 0.35), rgba(255, 122, 89, 0) 70%);
    pointer-events: none;
}
.st-key-hero > * { position: relative; z-index: 1; }
.marque { font-family: 'Bricolage Grotesque', Inter, sans-serif; font-weight: 800; font-size: 1.1rem; color: var(--texte); }
.titre-hero { font-size: 3.4rem; font-weight: 800; line-height: 1.02; margin: 16px 0 16px 0; max-width: 16ch; color: var(--texte); }
.titre-hero em { font-style: normal; color: var(--primaire-texte); }
.phrase-hero { font-size: 1.15rem; color: var(--texte-doux); max-width: 46ch; margin: 0 0 8px 0; }
.st-key-commencer button, .st-key-commencer_bas button {
    min-height: 56px; padding: 0 32px; border-radius: 16px; border: none;
    background: var(--accent) !important; color: #1A0E0A !important;
    box-shadow: 0 8px 24px rgba(255, 122, 89, 0.35);
}
.st-key-commencer button p, .st-key-commencer_bas button p { font-size: 1.15rem !important; font-weight: 800; }
.st-key-commencer button:hover, .st-key-commencer_bas button:hover { filter: brightness(1.04); }
.reperes { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 16px; }
.repere {
    display: inline-flex; align-items: center; gap: 6px; padding: 8px 14px; border-radius: 999px;
    background: var(--surface); border: 1px solid var(--bord); font-size: 0.9rem; font-weight: 600; color: var(--texte);
}
.note-hero { font-size: 0.8rem; color: var(--texte-doux); margin-top: 12px; }

/* --- Accueil : comment ça marche --- */
.etapes { display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; }
.etape { background: var(--surface); border: 1px solid var(--bord); border-radius: var(--rayon);
    padding: 24px; box-shadow: var(--ombre); animation: apparition 0.4s ease-out both; }
.numero-etape {
    display: inline-flex; align-items: center; justify-content: center; width: 40px; height: 40px;
    border-radius: 12px; background: var(--primaire); color: #FFFFFF; font-weight: 800; margin-bottom: 16px;
}
.etape:nth-child(2) .numero-etape { background: var(--accent); color: #1A0E0A; }
.etape:nth-child(3) .numero-etape { background: var(--texte); color: var(--fond); }
.titre-etape { font-family: 'Bricolage Grotesque', Inter, sans-serif; font-weight: 800; font-size: 1.2rem; margin-bottom: 4px; color: var(--texte); }
.texte-etape { color: var(--texte-doux); font-size: 0.95rem; margin: 0; }

/* --- Accueil : Bento Grid des domaines --- */
.bento { display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; grid-auto-rows: 1fr; grid-auto-flow: dense; }
.carte-accueil {
    display: flex; flex-direction: column; gap: 8px;
    background: var(--surface); border: 1px solid var(--bord); border-radius: var(--rayon);
    padding: 20px; box-shadow: var(--ombre);
    transition: transform 0.18s ease, box-shadow 0.18s ease, border-color 0.18s ease;
    animation: apparition 0.4s ease-out both;
}
.carte-accueil:hover { transform: translateY(-3px); box-shadow: var(--ombre-survol); border-color: var(--primaire); }
.carte-accueil.large { grid-column: span 2; }
.emoji-carte {
    font-size: 1.6rem; line-height: 1; width: 48px; height: 48px; display: flex; align-items: center;
    justify-content: center; border-radius: 14px; background: var(--primaire-doux);
}
.carte-accueil:nth-child(3n+2) .emoji-carte { background: var(--accent-doux); }
.carte-accueil:nth-child(3n) .emoji-carte { background: var(--vert-doux); }
.nom-carte { font-family: 'Bricolage Grotesque', Inter, sans-serif; font-size: 1.05rem; font-weight: 700; line-height: 1.25; color: var(--texte); }
.desc-carte { font-size: 0.88rem; color: var(--texte-doux); line-height: 1.45;
    display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }

/* --- Barre latérale --- */
[data-testid="stSidebar"] h2 { font-size: 1.15rem !important; }

/* --- Métriques --- */
[data-testid="stMetricValue"] { font-family: 'Bricolage Grotesque', Inter, sans-serif; font-weight: 800;
    font-size: 1.4rem !important; line-height: 1.2; }
div[data-testid="stMetricValue"] div[data-testid="stMarkdownContainer"] p,
[data-testid="stMetricValue"], [data-testid="stMetricValue"] * {
    white-space: normal !important; overflow: visible !important; text-overflow: clip !important; overflow-wrap: anywhere; }

/* --- Apparition douce --- */
@keyframes apparition { from { opacity: 0; transform: translateY(6px); } to { opacity: 1; transform: none; } }

/* --- Mobile d'abord --- */
@media (max-width: 900px) {
    .bento { grid-template-columns: repeat(2, 1fr); }
    .carte-accueil.large { grid-column: span 2; }
}
@media (max-width: 640px) {
    h1, .titre-page { font-size: 1.9rem !important; }
    .titre-hero { font-size: 2.3rem; }
    .st-key-hero { padding: 32px 20px !important; border-radius: 24px; }
    .st-key-hero::after { width: 160px; height: 160px; right: -70px; top: -70px; }
    .st-key-hero::before { display: none; }
    .etapes { grid-template-columns: 1fr; }
    .bento { gap: 12px; }
    .carte-accueil { padding: 16px; }
    .carte-accueil.large { grid-column: span 2; }
    [data-testid="stMarkdownContainer"] p.texte-carte-quiz { font-size: 1.35rem !important; }
    .st-key-carte_quiz { padding: 24px !important; min-height: 160px; }
    .grand-domaine { font-size: 1.5rem; }
    [data-testid="stMainBlockContainer"] { padding-left: 16px !important; padding-right: 16px !important; }
}

/* --- Pas d'animation si l'utilisateur les a désactivées --- */
@media (prefers-reduced-motion: reduce) {
    *, *::before, *::after { animation: none !important; transition: none !important; }
    [class*="st-key-cartelien_"]:hover, .carte-accueil:hover, .stButton > button:hover { transform: none !important; }
}
</style>
"""


def appliquer_style():
    # st.html et non st.markdown : le Markdown transformerait les « * » des sélecteurs CSS en italique.
    st.html(CSS)
