"""Mise en forme commune (CSS injecté) — propriétaire : Pablo (refonte visuelle : Charles).

Thème « cahier d'école », tons classiques : fond ivoire (quadrillage presque invisible), encre bleu
profond, accents bordeaux (boutons) et vert sapin (validation) ; mode sombre bleu nuit. Une seule police : Source Sans 3. Tout est hors ligne : polices dans app/static/fonts (voir .streamlit/config.toml),
dessins en SVG inline, aucune image ni feuille de style externe. Contraste texte/fond ≥ 4,5:1 (WCAG AA)
dans les deux modes. Sélecteurs stables seulement (data-testid, st-key-*, classes de l'appli), jamais
.st-emotion-cache-*. Animations coupées si prefers-reduced-motion.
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
/* ============ Couleurs : cahier sobre (clair) et bleu nuit (sombre) ============ */
:root {
    --papier: #F7F5F0;          /* fond ivoire */
    --fiche: #FCFBF8;           /* cartes, à peine plus claires que la page */
    --encre: #1F2A44;           /* texte principal, titres — 13:1 sur ivoire */
    --texte-doux: #5A5F66;      /* texte secondaire — 5,9:1 */
    --bordeaux: #7A2E3A;        /* accent principal : boutons, éléments importants — 8,5:1 */
    --bordeaux-pale: #F1E6E6;
    --sapin: #2F5D50;           /* accent secondaire : validation, « J'aime » — 6,9:1 */
    --sapin-pale: #E3ECE8;
    --trait: rgba(31, 42, 68, 0.55);     /* bordures fines à l'encre */
    --trait-doux: rgba(31, 42, 68, 0.18);
    --ombre-dure: rgba(31, 42, 68, 0.10); /* ombre nette décalée, jamais floue */
    --quadrillage: rgba(31, 42, 68, 0.035);
    --bouton-fond: #7A2E3A;
    --bouton-texte: #F7F5F0;    /* 8,5:1 */
    --selection-fond: #E9E2D0;  /* beige sable */
    --selection-bord: #1F2A44;
    --selection-texte: #1F2A44; /* 11:1 */
    --police-titre: 'Source Sans 3', 'Segoe UI', sans-serif;
    --police-texte: 'Source Sans 3', 'Segoe UI', sans-serif;
    /* Trait de plume sous les titres (SVG inline, aucune image externe) */
    --souligne: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 200 10' preserveAspectRatio='none'%3E%3Cpath d='M2 6 C 40 3, 80 7, 120 4.5 S 175 6, 198 4' stroke='%237A2E3A' stroke-width='2' stroke-linecap='round' fill='none'/%3E%3C/svg%3E");
    --rayon: 4px;
    /* Anciens noms (pages pas encore retouchées) → nouvelle palette */
    --primaire: var(--bordeaux); --primaire-texte: var(--encre); --primaire-doux: #E6E9EF;
    --accent: var(--bordeaux); --accent-texte: var(--bordeaux); --accent-doux: var(--bordeaux-pale);
    --fond: var(--papier); --surface: var(--fiche); --texte: var(--encre); --bord: var(--trait-doux);
    --graphite: var(--encre);
    --ombre: 2px 2px 0 var(--ombre-dure); --ombre-survol: 3px 3px 0 var(--ombre-dure);
    --vert-doux: var(--sapin-pale); --vert-texte: var(--sapin);
    --neutre-doux: #ECE9E1; --neutre-texte: #44484E;
}
@media (prefers-color-scheme: dark) {
    :root {
        --papier: #161B26;          /* bleu nuit */
        --fiche: #1E2533;
        --encre: #ECE8DF;           /* ivoire — 14:1 */
        --texte-doux: #B8B4AA;      /* 7,4:1 sur les cartes */
        --bordeaux: #D98C99;        /* bordeaux éclairci — 6,7:1 */
        --bordeaux-pale: #33242B;
        --sapin: #7FBFA9;           /* sapin éclairci — 8,1:1 */
        --sapin-pale: #1F3530;
        --trait: rgba(236, 232, 223, 0.45);
        --trait-doux: rgba(236, 232, 223, 0.16);
        --ombre-dure: rgba(0, 0, 0, 0.35);
        --quadrillage: rgba(236, 232, 223, 0.03);
        --bouton-fond: #D98C99;
        --bouton-texte: #161B26;    /* 6,7:1 */
        --selection-fond: #2C3446;
        --selection-bord: #ECE8DF;
        --selection-texte: #ECE8DF; /* 10:1 */
        --souligne: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 200 10' preserveAspectRatio='none'%3E%3Cpath d='M2 6 C 40 3, 80 7, 120 4.5 S 175 6, 198 4' stroke='%23D98C99' stroke-width='2' stroke-linecap='round' fill='none'/%3E%3C/svg%3E");
        --primaire-doux: #283044;
        --neutre-doux: #283044; --neutre-texte: #DAD6CD;
    }
}

/* ============ Chrome Streamlit : pas de Deploy, de menu ni de pied de page ============ */
[data-testid="stAppDeployButton"], [data-testid="stMainMenu"], #MainMenu, footer,
[data-testid="stStatusWidget"], [data-testid="stDecoration"] { display: none !important; }
[data-testid="stHeader"] { background: transparent !important; }

/* ============ Page : ivoire avec un quadrillage presque invisible ============ */
[data-testid="stApp"], [data-testid="stAppViewContainer"], [data-testid="stMain"] {
    background-color: var(--papier) !important;
    background-image:
        repeating-linear-gradient(to bottom, transparent 0 31px, var(--quadrillage) 31px 32px),
        repeating-linear-gradient(to right, transparent 0 31px, var(--quadrillage) 31px 32px) !important;
    background-attachment: local !important;
}

/* ============ Typographie ============ */
body, [data-testid="stApp"] { font-family: var(--police-texte); color: var(--encre); }
[data-testid="stMarkdownContainer"] p, [data-testid="stMarkdownContainer"] li { font-size: 1.05rem; }
h1, h2, h3, .titre-page, .titre-hero, .titre-section {
    font-family: var(--police-titre) !important; letter-spacing: 0; color: var(--encre) !important;
}
h1 { font-size: 2.1rem !important; font-weight: 700 !important; line-height: 1.2 !important; }
h2 { font-size: 1.6rem !important; font-weight: 700 !important; }
h3 { font-size: 1.3rem !important; font-weight: 600 !important; }
/* Titres soulignés d'un trait de plume bordeaux, une ligne de trait par ligne de texte */
.titre-hero, .titre-page, .titre-section {
    display: inline; background-image: var(--souligne); background-repeat: no-repeat;
    background-size: 100% 0.2em; background-position: 0 100%;
    -webkit-box-decoration-break: clone; box-decoration-break: clone; padding: 0 4px 0.1em 4px;
}
.titre-page { font-size: 2.1rem; font-weight: 700; line-height: 1.3; }
.sur-titre {
    display: inline-block; font-size: 0.9rem; font-weight: 700; letter-spacing: 0.08em; text-transform: uppercase;
    color: var(--bordeaux); margin-bottom: 8px;
}
.sous-titre { font-size: 1.1rem; color: var(--texte-doux); margin: 12px 0 16px 0; max-width: 60ch; }
.titre-section { font-size: 1.6rem; font-weight: 700; line-height: 1.5; }
[data-testid="stMarkdownContainer"]:has(.titre-section) { margin-top: 36px; }
[data-testid="stCaptionContainer"] { opacity: 1 !important; }
[data-testid="stCaptionContainer"] p { font-size: 1rem; }
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] *:not(a) { color: var(--texte-doux) !important; }

/* ============ Cartes (conteneurs à clé carte_* / cartelien_*) — retouchées à l'étape 2 ============ */
[class*="st-key-carte_"], [class*="st-key-cartelien_"] {
    background: var(--fiche) !important;
    border: 1px solid var(--trait) !important;
    border-radius: var(--rayon) !important;
    box-shadow: var(--ombre);
    padding: 20px !important;
    height: 100%;
}
[class*="st-key-cartelien_"] { transition: box-shadow 0.18s ease, border-color 0.18s ease; }
[class*="st-key-cartelien_"]:hover { box-shadow: var(--ombre-survol); border-color: var(--encre) !important; }
[data-testid="stHorizontalBlock"] { align-items: stretch; }
[data-testid="stColumn"] > [data-testid="stVerticalBlock"] { height: 100%; }
[data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [data-testid="stLayoutWrapper"] { flex: 1 1 auto; }
[class*="st-key-cartelien_"] .stButton { margin-top: auto; }

/* ============ Boutons — retouchés à l'étape 2 ============ */
.stButton > button, .stLinkButton > a, [data-testid="stBaseButton-pills"] {
    min-height: 44px; border-radius: var(--rayon); font-weight: 700;
    transition: box-shadow 0.12s ease, background-color 0.12s ease, border-color 0.12s ease;
}
[data-testid="stBaseButton-primary"] { background: var(--bouton-fond) !important; color: var(--bouton-texte) !important;
    border-color: var(--bouton-fond) !important; }
[data-testid="stBaseButton-primary"] p { color: var(--bouton-texte) !important; }
input, textarea, [data-baseweb="select"] > div { min-height: 44px; }

/* ============ Barres de progression — retouchées à l'étape 2 ============ */
[data-testid="stProgress"] p { font-weight: 700; color: var(--texte-doux); }
[data-testid="stProgress"] [role="progressbar"] > div > div { height: 10px !important; border-radius: 2px !important; }
[data-testid="stProgress"] [role="progressbar"] > div > div > div { border-radius: 2px !important; background: var(--bordeaux) !important; }

/* ============ Étiquettes ============ */
.etiquettes { display: flex; flex-wrap: wrap; gap: 8px; margin: 8px 0 12px 0; }
.etiquette {
    display: inline-flex; align-items: center; padding: 4px 10px; border-radius: 3px;
    font-size: 0.85rem; font-weight: 700; line-height: 1.3;
}
.etiquette-violet { background: var(--primaire-doux); color: var(--encre); }
.etiquette-corail { background: var(--accent-doux); color: var(--bordeaux); }
.etiquette-vert { background: var(--vert-doux); color: var(--vert-texte); }
.etiquette-neutre { background: var(--neutre-doux); color: var(--neutre-texte); }
.badge-hypothese {
    display: inline-block; padding: 2px 8px; border-radius: 3px;
    background: var(--accent-doux); color: var(--bordeaux); font-weight: 700; font-size: 0.75rem;
    letter-spacing: 0.04em; vertical-align: middle;
}
[data-testid="stMarkdownContainer"] p.titre-carte { font-family: var(--police-titre); font-size: 1.15rem; font-weight: 700;
    line-height: 1.3; margin: 0; color: var(--encre); }

/* ============ Résultats — retouchés à l'étape 2 ============ */
.grand-domaine { font-family: var(--police-titre); font-size: 1.5rem; font-weight: 700; line-height: 1.15; margin: 8px 0; color: var(--encre); }
.emoji-domaine { font-size: 2.2rem; line-height: 1; }
/* Carte de domaine courte : emoji, nom, une phrase, % de compatibilité (détail au clic) */
.domaine-court { display: flex; align-items: center; gap: 16px; margin-bottom: 8px; }
.domaine-court .texte-domaine { flex: 1 1 auto; min-width: 0; }
.domaine-court .grand-domaine { margin: 0 0 4px 0; }
.phrase-domaine { margin: 0; color: var(--texte-doux); font-size: 1rem; line-height: 1.45; }
.pct-domaine { display: flex; flex-direction: column; align-items: flex-end; gap: 4px; flex: 0 0 auto; }
.valeur-pct { font-size: 1.6rem; font-weight: 700; color: var(--bordeaux); line-height: 1; }
.rang {
    display: inline-block; padding: 4px 12px; border-radius: 3px;
    background: var(--bouton-fond); color: var(--bouton-texte); font-weight: 700; font-size: 0.9rem;
}

/* ============ Quiz de cartes — retouché à l'étape 2 ============ */
.st-key-carte_quiz { min-height: 200px; justify-content: center; padding: 32px !important; }
[data-testid="stMarkdownContainer"] p.texte-carte-quiz { font-family: var(--police-texte);
    font-size: 1.6rem !important; font-weight: 700; line-height: 1.3; margin: 0; color: var(--encre); }

/* ============ Questionnaire (présentation + QCM) : titres de questions et cartes de choix ============
   Titres : Source Sans 3 600, bleu encre. Cartes (conteneurs choix_cartes_*, app/choix_cartes.py) : hauteur automatique,
   texte jamais coupé ni remplacé par « … », 12 px entre les cartes, carte choisie en sable + bord encre. */
[data-testid="stMarkdownContainer"] p.titre-question {
    font-family: var(--police-texte); font-size: 1.4rem; font-weight: 600; line-height: 1.3;
    color: var(--encre); margin: 0 0 14px 0;
}
[class*="st-key-choix_cartes_"] [data-testid="stHorizontalBlock"] { gap: 12px !important; }
[class*="st-key-choix_cartes_"] [data-testid="stVerticalBlock"] { gap: 12px !important; }
[class*="st-key-choix_cartes_"] .stButton > button {
    height: auto !important; min-height: 48px; padding: 12px 16px; justify-content: flex-start; align-items: center;
    text-align: left; white-space: normal !important; overflow: visible !important;
    border: 1px solid var(--trait); background: var(--fiche); color: var(--encre); box-shadow: none;
}
[class*="st-key-choix_cartes_"] .stButton > button * {
    white-space: normal !important; overflow: visible !important; text-overflow: clip !important;
    overflow-wrap: break-word; word-break: normal; -webkit-line-clamp: unset !important; max-height: none !important;
}
[class*="st-key-choix_cartes_"] .stButton > button [data-testid="stMarkdownContainer"] { min-width: 0; flex: 1 1 auto; }
[class*="st-key-choix_cartes_"] .stButton > button p {
    font-family: var(--police-texte); font-size: 1rem !important; font-weight: 400; line-height: 1.35;
    text-align: left; color: var(--encre); margin: 0;
}
[class*="st-key-choix_cartes_"] .stButton > button:hover:not(:disabled) { border-color: var(--encre); }
[class*="st-key-choix_cartes_"] .stButton > button:disabled { opacity: 0.5; }
[class*="st-key-choix_cartes_"] .stButton > button[kind="primary"] {
    background: var(--selection-fond) !important; color: var(--selection-texte) !important;
    border: 1px solid var(--selection-bord) !important; box-shadow: inset 0 0 0 1px var(--selection-bord) !important;
}
[class*="st-key-choix_cartes_"] .stButton > button[kind="primary"] p,
[class*="st-key-choix_cartes_"] .stButton > button[kind="primary"] span { color: var(--selection-texte) !important; }

/* ============ Quiz de cartes : swipe (app/swipe.py) ============ */
/* La carte texte de secours disparaît dès que le composant swipe a confirmé son chargement. */
body[data-swipe-pret="oui"] .st-key-carte_quiz { display: none !important; }
.st-key-boutons_swipe [data-testid="stHorizontalBlock"] { flex-wrap: nowrap !important; gap: 16px; }
.st-key-boutons_swipe [data-testid="stColumn"] { min-width: 0 !important; width: auto !important; flex: 1 1 0 !important; }
.st-key-swipe_non button, .st-key-swipe_oui button { min-height: 64px; border-width: 2px; background: var(--fiche); }
.st-key-swipe_non button p, .st-key-swipe_oui button p { font-size: 1.2rem !important; font-weight: 700; }
.st-key-swipe_non button { border-color: var(--bordeaux); }
.st-key-swipe_oui button { border-color: var(--sapin); }
.st-key-swipe_passe { width: 100% !important; display: flex !important; justify-content: center; }
.st-key-swipe_passe .stButton { display: flex; justify-content: center; width: 100%; }
.st-key-swipe_passe button p { font-size: 1.05rem !important; color: var(--texte-doux); }

/* ============ Accueil : page de garde ============ */
.st-key-hero {
    position: relative; background: transparent; border: none; border-radius: 0;
    padding: 36px 32px 40px 56px !important;
    /* ligne de marge bordeaux, fine, comme sur une copie */
    background-image: linear-gradient(to right, transparent 32px, var(--bordeaux) 32px 33.5px, transparent 33.5px);
}
.marque {   /* étiquette de cahier « Nom / Classe » */
    display: inline-block; font-family: var(--police-titre); font-weight: 700; font-size: 1.25rem; line-height: 1.3;
    color: var(--encre); background: var(--fiche); padding: 4px 22px; border: 1.5px solid var(--encre); border-radius: 10px;
    box-shadow: inset 0 0 0 3px var(--fiche), inset 0 0 0 4px var(--trait-doux);
}
h1.titre-hero { font-size: 3rem !important; font-weight: 700; line-height: 1.25 !important; max-width: none; }
[data-testid="stMarkdownContainer"]:has(.titre-hero) h1.titre-hero { padding: 0 4px 0.1em 4px; margin: 0; }
.logo-accueil img { display: block; width: 260px; max-width: 70vw; height: auto; }
@media (prefers-color-scheme: dark) {  /* barre latérale : logo au texte clair sur fond sombre */
    [data-testid="stSidebarHeader"] img, [data-testid="stHeaderLogo"], [data-testid="stSidebarLogo"],
    img[data-testid="stLogo"] { content: url("app/static/logo_sombre.png"); }
}
p.intertitre-formation { font-weight: 700; font-size: 1.15rem; color: var(--encre); margin: 18px 0 4px 0; }
p.texte-formation { font-size: 1.05rem; line-height: 1.6; color: var(--encre); margin: 0 0 6px 0; max-width: 75ch; }
.slogan { font-size: 1.25rem; font-weight: 600; color: var(--bordeaux); margin: 4px 0 8px 0; }
[data-testid="stSidebarHeader"] img, [data-testid="stLogo"] { height: 3rem !important; max-height: 3rem !important; }
/* Liste des métiers : grandes cartes horizontales (Charles) */
p.compat-metier { margin: 2px 0 4px 0; font-weight: 600; color: var(--sapin); font-size: 1rem; }
p.phrase-metier { margin: 0; color: var(--texte-doux); font-size: 1rem; line-height: 1.45; }
[class*="st-key-fiche_"] button { min-height: 48px; font-size: 1.4rem; font-weight: 700; }
.phrase-hero { font-size: 1.2rem; color: var(--texte-doux); max-width: 52ch; margin: 20px 0 12px 0; line-height: 1.55; }
/* « Commencer » : bouton bordeaux plein, double filet comme un tampon discret */
.st-key-commencer button, .st-key-commencer_bas button {
    min-height: 56px; padding: 0 30px; border-radius: 4px;
    background: var(--bouton-fond) !important; color: var(--bouton-texte) !important;
    border: 1px solid var(--bouton-fond) !important;
    box-shadow: inset 0 0 0 3px var(--bouton-fond), inset 0 0 0 4px var(--bouton-texte) !important;
}
.st-key-commencer button p, .st-key-commencer_bas button p {
    font-size: 1.15rem !important; font-weight: 700; letter-spacing: 0.06em; text-transform: uppercase;
    color: var(--bouton-texte) !important;
}
.st-key-commencer button:hover, .st-key-commencer_bas button:hover { filter: brightness(1.08); }
/* Repères : petites étiquettes sobres */
.reperes { display: flex; flex-wrap: wrap; gap: 10px; margin-top: 18px; }
.repere {
    display: inline-flex; align-items: center; gap: 6px; padding: 6px 14px; border-radius: 3px;
    background: var(--fiche); border: 1px solid var(--trait-doux);
    font-size: 1rem; font-weight: 700; color: var(--encre);
}
.note-hero { font-size: 1rem; color: var(--texte-doux); margin-top: 14px; font-style: italic; }

/* ============ Accueil : comment ça marche ============ */
.etapes { display: grid; grid-template-columns: repeat(3, 1fr); gap: 20px; margin-top: 12px; }
.etape {
    position: relative; background: var(--fiche); border: 1px solid var(--trait-doux); border-radius: var(--rayon);
    padding: 20px 20px 20px 40px; box-shadow: var(--ombre);
    background-image: linear-gradient(to right, transparent 22px, var(--bordeaux) 22px 23.5px, transparent 23.5px);
}
.numero-etape {   /* numéro entouré à la plume */
    display: inline-flex; align-items: center; justify-content: center; width: 44px; height: 44px;
    font-family: var(--police-titre); font-size: 1.3rem; font-weight: 700; color: var(--bordeaux);
    border: 1.5px solid var(--bordeaux); border-radius: 50%; margin-bottom: 10px;
}
.titre-etape { font-family: var(--police-titre); font-weight: 600; font-size: 1.2rem; line-height: 1.3;
    margin-bottom: 6px; color: var(--encre); }
.texte-etape { color: var(--encre); font-size: 1.05rem; line-height: 1.5; margin: 0; }

/* ============ Accueil : les domaines en fiches ============ */
.bento { display: grid; grid-template-columns: repeat(4, 1fr); gap: 20px; grid-auto-rows: 1fr; grid-auto-flow: dense;
    margin-top: 12px; }
.carte-accueil {
    display: flex; flex-direction: column; gap: 8px;
    background: var(--fiche); border: 1px solid var(--trait-doux); border-radius: var(--rayon);
    padding: 18px 18px 18px 36px; box-shadow: var(--ombre);
    background-image: linear-gradient(to right, transparent 20px, var(--bordeaux) 20px 21.5px, transparent 21.5px);
    transition: box-shadow 0.18s ease, border-color 0.18s ease;
}
.carte-accueil:hover { box-shadow: var(--ombre-survol); border-color: var(--trait); }
.carte-accueil.large { grid-column: span 2; }
.emoji-carte {
    font-size: 1.6rem; line-height: 1; width: 46px; height: 46px; display: flex; align-items: center;
    justify-content: center; border-radius: 3px; border: 1px solid var(--trait-doux); background: var(--papier);
}
.nom-carte { font-family: var(--police-titre); font-size: 1.15rem; font-weight: 600; line-height: 1.3; color: var(--encre); }
.desc-carte { font-size: 1.05rem; color: var(--texte-doux); line-height: 1.45;
    display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }

/* ============ Barre latérale ============ */
[data-testid="stSidebar"] h2 { font-size: 1.2rem !important; }

/* ============ Métriques ============ */
[data-testid="stMetricValue"] { font-family: var(--police-titre); font-weight: 700; font-size: 1.4rem !important; line-height: 1.25; }
div[data-testid="stMetricValue"] div[data-testid="stMarkdownContainer"] p,
[data-testid="stMetricValue"], [data-testid="stMetricValue"] * {
    white-space: normal !important; overflow: visible !important; text-overflow: clip !important; overflow-wrap: anywhere; }

/* ============ Mobile d'abord ============ */
@media (max-width: 900px) {
    .bento { grid-template-columns: repeat(2, 1fr); }
    .carte-accueil.large { grid-column: span 2; }
}
@media (max-width: 640px) {
    h1, .titre-page { font-size: 1.7rem !important; }
    h1.titre-hero { font-size: 2.1rem !important; }
    .titre-section { font-size: 1.4rem; }
    .st-key-hero { padding: 24px 8px 28px 34px !important;
        background-image: linear-gradient(to right, transparent 18px, var(--bordeaux) 18px 19.5px, transparent 19.5px); }
    .etapes { grid-template-columns: 1fr; }
    .bento { grid-template-columns: 1fr; gap: 14px; }
    .carte-accueil.large { grid-column: span 1; }
    [data-testid="stMarkdownContainer"] p.texte-carte-quiz { font-size: 1.35rem !important; }
    .st-key-carte_quiz { padding: 24px !important; min-height: 160px; }
    .grand-domaine { font-size: 1.35rem; }
    .domaine-court { flex-wrap: wrap; gap: 10px; }
    .pct-domaine { flex-direction: row; align-items: center; }
    [data-testid="stMainBlockContainer"] { padding-left: 16px !important; padding-right: 16px !important; }
}

/* ============ Pas d'animation si l'utilisateur les a désactivées ============ */
@media (prefers-reduced-motion: reduce) {
    *, *::before, *::after { animation: none !important; transition: none !important; }
}
</style>
"""


def appliquer_style():
    # st.html et non st.markdown : le Markdown transformerait les « * » des sélecteurs CSS en italique.
    st.html(CSS)
