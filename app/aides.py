"""Écran « Mes aides financières » — propriétaire : Charles (règles : engine/aides.py, data/aides.csv).

Questionnaire court (5 questions obligatoires, en grandes cartes) puis les aides PROBABLES, chacune avec
une phrase d'explication, « Éligibilité probable, à confirmer » et le lien du simulateur officiel.
Aucun montant ni barème. Pas de question sur les revenus ni la fratrie : sans barème, elles ne changeraient
rien ; le simulateur officiel les demande lui-même.
"""

import streamlit as st

from app.choix_cartes import choix_cartes
from app.navigation import libelle_retour, revenir
from app.questionnaire_continu import titre_question
from app.style import carte, echapper
from engine.aides import MENTION, PREFIXE, QUESTIONS, aides_probables
from engine.demarrage import MESSAGE_REPONSE

TITRE = "Mes aides financières"


def reponses_aides(etat) -> dict:
    return {cle: etat.get(PREFIXE + cle) for cle, _, _ in QUESTIONS}


def ecran_aides():
    st.title(TITRE)
    st.caption("Quelques questions pour repérer les aides que tu pourrais demander. Rien n'est envoyé : "
               "tout reste sur ton appareil.")
    for cle, texte, options in QUESTIONS:
        with carte(f"aide_{cle}"):
            titre_question(texte)
            choix_cartes(PREFIXE + cle, options, prefixe_boutons="w_")
    reponses = reponses_aides(st.session_state)
    if not all(reponses[cle] in options for cle, _, options in QUESTIONS):
        st.info(MESSAGE_REPONSE.replace("cette question", "toutes les questions") + " (puis tes aides s'affichent)")
    else:
        st.subheader("Les aides que tu pourrais demander")
        for aide in aides_probables(reponses):
            with carte(f"aide_resultat_{aide['id']}"):
                st.markdown(f'<p class="titre-carte">{echapper(aide["nom"])}</p>'
                            f'<span class="badge-hypothese">{MENTION.upper()}</span>', unsafe_allow_html=True)
                st.write(aide["explication"])
                st.markdown(f"[Simulateur officiel]({aide['lien_simulateur']})")
        st.caption("Règles simplifiées de l'équipe (HYPOTHÈSE, à vérifier par Axel), sans montant : seul le "
                   "simulateur officiel peut confirmer ton droit et calculer un montant.")
    if st.button(libelle_retour(), key="aides_retour"):
        revenir()
