"""2e liste « précise ta formation » du quiz de présentation — propriétaire : Charles.

Affichée sous « Ta situation actuelle » (formation en cours) et sous « Tes diplômes » (un choix
par diplôme coché). Listes et nettoyage : engine/precisions.py. Réponse dans
st.session_state[CLE_DETAIL], hors du profil (nettoyer_profil le reconstruit au lancement du quiz).
"""

import re

import streamlit as st

from engine.demarrage import DIPLOMES, SITUATION, SPECIALITES
from engine.precisions import (
    AUTRE, AUTRE_MAX, CLE_DETAIL, ECOLE, MULTI, TEXTE, nettoyer_detail, options_affichees,
    precision_complete, precision_diplome, precision_situation,
)

PREFIXE_WIDGETS = "w_prec_"
PREFIXE_EN_COURS = PREFIXE_WIDGETS + "en_cours_"
PREFIXE_OBTENUS = PREFIXE_WIDGETS + "obtenu_"


def detail() -> dict:
    d = st.session_state.setdefault(CLE_DETAIL, {})
    d.setdefault("en_cours", {})
    d.setdefault("obtenus", {})
    return d


def _cle(texte) -> str:
    return re.sub(r"[^0-9A-Za-z]+", "_", str(texte)).strip("_")


def _oublier_widgets(prefixe):
    for cle in [c for c in st.session_state if str(c).startswith(prefixe)]:
        del st.session_state[cle]


def _valeur(fonction, cle, stockage, champ, label, defaut=None, **kwargs):
    """Widget qui garde sa valeur d'une page à l'autre (même principe que champ() de main.py)."""
    if cle not in st.session_state:
        valeur = stockage.get(champ)
        st.session_state[cle] = defaut if valeur is None else valeur
    valeur = fonction(label, key=cle, **kwargs)
    stockage[champ] = valeur
    return valeur


def _liste(label, options, cle, reponse):
    choix = _valeur(st.selectbox, cle, reponse, "precision", label, options=options, index=None,
                    placeholder="Choisis dans la liste…")
    if choix == AUTRE:
        _valeur(st.text_input, cle + "_autre", reponse, "autre", "Précise (texte libre)", defaut="",
                max_chars=AUTRE_MAX, placeholder="ex. intitulé exact de ta formation")
    else:
        reponse["autre"] = ""
        st.session_state.pop(cle + "_autre", None)


def _widgets(spec, reponse, cle):
    if spec["type"] == TEXTE:
        _valeur(st.text_input, cle + "_autre", reponse, "autre", spec["label"], defaut="", max_chars=AUTRE_MAX)
    elif spec["type"] == MULTI:
        _valeur(st.multiselect, cle, reponse, "precision", spec["label"], defaut=[], options=spec["options"],
                max_selections=spec.get("max_selections"), placeholder="Choisis dans la liste…")
    elif spec["type"] == ECOLE:
        avant = reponse.get("ecole")
        ecole = _valeur(st.selectbox, cle + "_ecole", reponse, "ecole", spec["label"], options=spec["options"],
                        index=None, placeholder="Choisis dans la liste…")
        if ecole != avant:  # autre école : la spécialité repart de zéro
            reponse.pop("precision", None)
            reponse.pop("autre", None)
        if ecole:
            _liste(f"Ta spécialité ({ecole.lower()})", options_affichees(spec, ecole), f"{cle}_{_cle(ecole)}",
                   reponse)
    else:
        _liste(spec["label"], options_affichees(spec), cle, reponse)
    # Source de la liste (spec["source"]) : plus affichée sous la question, gardée dans engine/precisions.py.


def afficher_precision_situation(situation) -> bool:
    """Sous « Ta situation actuelle » : précision de la formation en cours (si elle en a une).

    Renvoie True si la précision est remplie (ou s'il n'y en a pas) : elle est obligatoire.
    """
    d = detail()
    if d["en_cours"].get("type") != situation:  # nouvelle situation : la précision repart de zéro
        d["en_cours"] = {"type": situation} if situation else {}
        _oublier_widgets(PREFIXE_EN_COURS)
    spec = precision_situation(situation)
    if spec is None:
        d["en_cours"] = {}
        return True
    _widgets(spec, d["en_cours"], PREFIXE_EN_COURS + _cle(situation))
    return precision_complete(spec, d["en_cours"])


def afficher_precisions_diplomes(diplomes) -> bool:
    """Sous « Tes diplômes » : une précision par diplôme coché qui en a une.

    Renvoie True si toutes les précisions affichées sont remplies.
    """
    obtenus = detail()["obtenus"]
    for ancien in [d for d in obtenus if d not in (diplomes or [])]:
        del obtenus[ancien]
        _oublier_widgets(PREFIXE_OBTENUS + _cle(ancien))
    completes = True
    for diplome in diplomes or []:
        spec = precision_diplome(diplome, SPECIALITES)
        if spec is not None:
            reponse = obtenus.setdefault(diplome, {})
            _widgets(spec, reponse, PREFIXE_OBTENUS + _cle(diplome))
            completes = precision_complete(spec, reponse) and completes
    return completes


def oublier_precisions(etape):
    """« Passer » : efface la précision de l'étape passée."""
    if etape == SITUATION:
        detail()["en_cours"] = {}
        _oublier_widgets(PREFIXE_EN_COURS)
    elif etape == DIPLOMES:
        detail()["obtenus"] = {}
        _oublier_widgets(PREFIXE_OBTENUS)


def finaliser_precisions(profil):
    """Au lancement du quiz : ne garde que les précisions cohérentes avec le profil nettoyé."""
    st.session_state[CLE_DETAIL] = nettoyer_detail(detail(), profil.get("situation"), profil.get("diplomes"),
                                                   SPECIALITES)


def effacer_precisions():
    """« Recommencer » : tout effacer."""
    st.session_state.pop(CLE_DETAIL, None)
    _oublier_widgets(PREFIXE_WIDGETS)
