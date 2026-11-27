"""Page d'accueil — propriétaire : Pablo.

Titre, accroche, bannière d'images locales (app/assets/, sinon un dégradé), les 7 domaines, « Commencer ».
Aucune image chargée depuis internet.
"""

from pathlib import Path

import streamlit as st

from app.navigation import aller_a
from app.style import EMOJIS_DOMAINES
from engine.profil import charger_domaines

DOSSIER_ASSETS = Path(__file__).resolve().parent / "assets"
EXTENSIONS_IMAGES = {".jpg", ".jpeg", ".png", ".webp"}
NB_IMAGES_MAX = 4
ACCROCHE = "Trouve ce qui te correspond, même si tu ne sais pas encore quoi faire"


def images_banniere(dossier=DOSSIER_ASSETS):
    """Images de la bannière, triées par nom (au plus NB_IMAGES_MAX). Liste vide si aucune."""
    if not dossier.is_dir():
        return []
    images = sorted(p for p in dossier.iterdir() if p.suffix.lower() in EXTENSIONS_IMAGES)
    return images[:NB_IMAGES_MAX]


@st.cache_data
def _domaines():
    return charger_domaines()


def _banniere():
    images = images_banniere()
    if not images:
        st.markdown('<div class="banniere-degrade"></div>', unsafe_allow_html=True)
        return
    for colonne, image in zip(st.columns(len(images)), images):
        colonne.image(str(image))


def _grille_domaines():
    df = _domaines()
    lignes = [df.iloc[:4], df.iloc[4:]]
    for ligne in lignes:
        if ligne.empty:
            continue
        for colonne, (_, domaine) in zip(st.columns(4), ligne.iterrows()):
            with colonne.container(border=True):
                emoji = EMOJIS_DOMAINES.get(domaine["id"], "🧭")
                st.markdown(
                    f'<div class="carte-accueil"><div class="emoji-carte">{emoji}</div>'
                    f'<div class="nom-carte">{domaine["nom"]}</div>'
                    f'<div class="desc-carte">{domaine["description"]}</div></div>',
                    unsafe_allow_html=True,
                )


def ecran_accueil():
    st.markdown('<div class="titre-accueil">🧭 Chemins</div>'
                f'<div class="accroche-accueil">{ACCROCHE}</div>', unsafe_allow_html=True)
    _banniere()
    st.markdown("### Les 7 grands domaines à explorer")
    _grille_domaines()
    st.write("")
    _, milieu, _ = st.columns([1, 2, 1])
    if milieu.button("Commencer →", key="commencer", type="primary", use_container_width=True):
        aller_a("presentation")
    st.caption("Ce sont des pistes à explorer, pas un test ni un verdict. Aucun compte : tout reste "
               "sur ton appareil.")
