"""Navigation entre les écrans — propriétaire : Pablo.

L'écran affiché est st.session_state["ecran"]. Le parcours principal suit PARCOURS ;
l'écran du menu (opportunités) se referme sur l'écran où l'on était.
"""

import streamlit as st

PARCOURS = [
    "accueil", "presentation", "quiz", "resultat", "metiers", "fiche_metier", "etablissements",
]
TITRES = {
    "accueil": "Accueil", "presentation": "Quiz de départ", "quiz": "Quiz",
    "resultat": "Mes domaines", "metiers": "Métiers d'un domaine", "fiche_metier": "Fiche métier",
    "etablissements": "Formation",
}
ECRANS_MENU = {"opportunites"}
# Anciens écrans : « demarrage » et « qcm » (QCM général séparé, supprimé) → quiz de départ.
ANCIENS_NOMS = {"demarrage": "presentation", "qcm": "presentation"}


def changer_ecran(ecran):
    """Change d'écran sans relancer la page. Retient d'où l'on vient pour les écrans du menu."""
    actuel = st.session_state.get("ecran")
    if ecran in ECRANS_MENU and actuel not in ECRANS_MENU:
        st.session_state["ecran_precedent"] = actuel
    st.session_state["ecran"] = ecran


def aller_a(ecran):
    changer_ecran(ecran)
    st.rerun()


def ecran_de_retour():
    return st.session_state.get("ecran_precedent") or "resultat"


def revenir():
    """Ferme un écran du menu et revient là où l'on était."""
    aller_a(ecran_de_retour())


def libelle_retour():
    ecran = ecran_de_retour()
    return "← Revenir à mes pistes" if ecran == "resultat" else f"← Revenir : {TITRES.get(ecran, ecran)}"


def voisin(ecran, decalage):
    """Écran précédent (-1) ou suivant (+1) dans le parcours, ou None."""
    if ecran not in PARCOURS:
        return None
    i = PARCOURS.index(ecran) + decalage
    return PARCOURS[i] if 0 <= i < len(PARCOURS) else None
