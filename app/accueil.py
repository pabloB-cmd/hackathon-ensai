"""Page d'accueil — propriétaire : Pablo (refonte visuelle : Charles).

Bandeau (accroche, « Commencer », repères), « Comment ça marche » en 3 étapes,
les domaines de domaines.csv en Bento Grid, bannière d'images locales facultative (app/assets/).
Aucune image ni police chargée depuis internet.
"""

from pathlib import Path

import pandas as pd
import streamlit as st

from app.navigation import aller_a
from app.style import echapper, emoji_domaine
from engine.profil import charger_domaines

DOSSIER_ASSETS = Path(__file__).resolve().parent / "assets"
FICHIER_FORMATIONS = Path(__file__).resolve().parent.parent / "data" / "formations.csv"
EXTENSIONS_IMAGES = {".jpg", ".jpeg", ".png", ".webp"}
NB_IMAGES_MAX = 4
ACCROCHE = "Trouve ta voie, même si tu ne sais pas encore quoi faire"
PHRASE = ("Swipe des situations du quotidien, découvre 3 domaines qui te ressemblent, "
          "puis les métiers et les formations qui vont avec.")
LOGO = str(Path(__file__).resolve().parent / "static" / "logo.png")
SLOGAN = "Swipe, trouve ton cap."
DUREE_QUIZ = "5 min"  # HYPOTHÈSE : estimation de l'équipe (présentation + quelques dizaines de cartes)
ETAPES_ACCUEIL = [
    ("Quiz", "Tu swipes des situations : ça te parle, pas pour toi, ou tu ne sais pas."),
    ("Profil", "On te propose 3 domaines, avec les raisons. Des pistes, pas un verdict."),
    ("Métiers et formations", "Tu explores les métiers puis les formations Parcoursup qui y mènent."),
]


def images_banniere(dossier=DOSSIER_ASSETS):
    """Images de la bannière, triées par nom (au plus NB_IMAGES_MAX). Liste vide si aucune."""
    if not dossier.is_dir():
        return []
    images = sorted(p for p in dossier.iterdir() if p.suffix.lower() in EXTENSIONS_IMAGES)
    return images[:NB_IMAGES_MAX]


@st.cache_data
def _domaines():
    return charger_domaines()


@st.cache_data
def nb_formations(fichier=FICHIER_FORMATIONS):
    """Nombre de formations de data/formations.csv (RÉEL, Parcoursup 2025) ; None si fichier absent."""
    try:
        return len(pd.read_csv(fichier, usecols=[0]))
    except (OSError, ValueError):
        return None


def _nombre(n):
    return f"{n:,}".replace(",", " ")


def _bandeau():
    with st.container(key="hero"):
        # Logo sur fond transparent ; version claire du texte en mode sombre (Charles).
        st.markdown(
            '<picture class="logo-accueil">'
            '<source srcset="app/static/logo_sombre.png" media="(prefers-color-scheme: dark)">'
            '<img src="app/static/logo_transparent.png" alt="CapOrient" width="260"></picture>'
            f'<p class="slogan">{echapper(SLOGAN)}</p>'
            f'<h1 class="titre-hero">{echapper(ACCROCHE)}</h1>'
            f'<p class="phrase-hero">{echapper(PHRASE)}</p>',
            unsafe_allow_html=True,
        )
        if st.button("Commencer", key="commencer", type="primary"):
            aller_a("presentation")
        n = nb_formations()
        reperes = [DUREE_QUIZ, "Gratuit, sans compte"]
        notes = [f"{DUREE_QUIZ} : estimation de l'équipe (HYPOTHÈSE)"]
        if n:
            reperes.append(f"{_nombre(n)} formations")
            notes.append(f"{_nombre(n)} formations : RÉEL, Parcoursup 2025 (MESR)")
        st.markdown(
            '<div class="reperes">' + "".join(f'<span class="repere">{echapper(r)}</span>' for r in reperes)
            + f'</div><div class="note-hero">{echapper(" · ".join(notes))}. '
            "Des pistes à explorer, pas un test ni un verdict.</div>",
            unsafe_allow_html=True,
        )


def _banniere():
    """Images locales facultatives (app/assets/) ; rien si le dossier est vide."""
    images = images_banniere()
    if images:
        for colonne, image in zip(st.columns(len(images)), images):
            colonne.image(str(image))


def _comment_ca_marche():
    etapes = "".join(
        f'<div class="etape"><div class="numero-etape">{i}</div>'
        f'<div class="titre-etape">{echapper(titre)}</div><p class="texte-etape">{echapper(texte)}</p></div>'
        for i, (titre, texte) in enumerate(ETAPES_ACCUEIL, start=1)
    )
    st.markdown(f'<div class="titre-section">Comment ça marche</div><div class="etapes">{etapes}</div>',
                unsafe_allow_html=True)


def _grille_domaines():
    df = _domaines()
    # Bento : quelques blocs doubles pour remplir des lignes complètes de 4 (présentation seulement).
    larges = {0, 7, 12}
    larges = set(sorted(larges)[:(-len(df)) % 4])
    cartes = "".join(
        f'<div class="carte-accueil{" large" if i in larges else ""}">'
        f'<div class="emoji-carte">{emoji_domaine(d)}</div>'
        f'<div class="nom-carte">{echapper(d["nom"])}</div>'
        f'<div class="desc-carte">{echapper(d["description"])}</div></div>'
        for i, (_, d) in enumerate(df.iterrows())
    )
    st.markdown(f'<div class="titre-section">Les {len(df)} grands domaines à explorer</div>'
                f'<div class="bento">{cartes}</div>', unsafe_allow_html=True)


def ecran_accueil():
    _bandeau()
    _banniere()
    _comment_ca_marche()
    _grille_domaines()
    st.write("")
    if st.button("Commencer le quiz", key="commencer_bas", type="primary"):
        aller_a("presentation")
    st.caption("Ce sont des pistes à explorer, pas un test ni un verdict. Aucun compte : tout reste "
               "sur ton appareil.")
