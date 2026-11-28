"""Questions obligatoires du QCM « Quelques questions sur toi » — propriétaire : Charles.

Même règle que le quiz de présentation (engine/demarrage.py, reponse_valide) : choix unique → une
option de la liste ; choix multiple → au moins une case. En plus : « Autre » coché → champ texte rempli.
Même affichage : « Suivant » grisé et le même message (MESSAGE_REPONSE) sous le bouton.
"""

import streamlit as st

from engine.demarrage import MESSAGE_REPONSE
from engine.precisions import AUTRE, AUTRE_MAX
from engine.questionnaires.commun import CHOIX, LISTE, MULTI, est_vide

# Texte de « Autre », gardé d'un écran à l'autre. Commence par « w_q_ » comme les widgets du QCM :
# effacé par « Recommencer » (app/qcm.py, effacer_reponses_questionnaires).
PREFIXE_AUTRE = "w_q_autre_"

__all__ = ["MESSAGE_REPONSE", "PREFIXE_AUTRE", "champ_autre", "reponse_question_valide"]


def reponse_question_valide(q, reponse, autre="") -> bool:
    if q["type"] in (CHOIX, LISTE):
        return reponse in q["options"]
    if q["type"] == MULTI:
        choix = [o for o in (reponse or []) if o in q["options"]]
        return bool(choix) and (AUTRE not in choix or bool((autre or "").strip()))
    return not est_vide(reponse)


def champ_autre(q, prefixe_widget) -> str:
    """Champ « Précise » sous un choix multiple où « Autre » est coché. Renvoie le texte saisi."""
    if q["type"] != MULTI or AUTRE not in (st.session_state.get(q["cle"]) or []):
        return ""
    stockage, cle_widget = PREFIXE_AUTRE + q["cle"], f"{prefixe_widget}{q['cle']}_autre"
    if cle_widget not in st.session_state:
        st.session_state[cle_widget] = st.session_state.get(stockage, "")
    texte = st.text_input("Précise « Autre »", key=cle_widget, max_chars=AUTRE_MAX,
                          placeholder="ex. Économie-gestion")
    st.session_state[stockage] = texte
    return texte
