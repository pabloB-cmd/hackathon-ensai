"""Un seul questionnaire continu : présentation (app/main.py) puis QCM (app/qcm.py) — propriétaire : Charles.

Les deux parties affichent le même titre, la même barre « Question X / N » (numérotation continue),
le même titre de question (Source Sans 3 en 600, CSS .titre-question) et le même pied : « ← Précédent » / « Suivant → »
grisé tant qu'il n'y a pas de réponse, avec le message dessous. Pas de « Passer ».
"""

import streamlit as st

from app.style import echapper
from engine.demarrage import DIPLOMES, MESSAGE_REPONSE, SPECIALITES_ETAPE, TITRES_ETAPES, etapes, nb_specialites_max
from engine.questionnaires import general

TITRE = "🧭 Quiz de présentation"
# Titre affiché pour chaque étape de la présentation (sinon TITRES_ETAPES).
TITRES_QUESTIONS = {DIPLOMES: "Les diplômes que tu as déjà obtenus"}


def nb_presentation(situation) -> int:
    return len(etapes(situation))


def total_questions(situation) -> int:
    return nb_presentation(situation) + len(general.QUESTIONS)


def titre_etape(etape, situation) -> str:
    if etape == SPECIALITES_ETAPE:
        return f"Tes spécialités ({nb_specialites_max(situation)} au maximum)"
    return TITRES_QUESTIONS.get(etape, TITRES_ETAPES[etape])


def entete(numero, total):
    st.title(TITRE)
    st.progress(numero / total, text=f"Question {numero} / {total}")


def titre_question(texte):
    st.markdown(f'<p class="titre-question">{echapper(texte)}</p>', unsafe_allow_html=True)


def pied(peut_continuer, message=MESSAGE_REPONSE):
    """« ← Précédent » et « Suivant → » (grisé sans réponse, message dessous). Renvoie (précédent, suivant)."""
    st.divider()
    col_retour, col_suivant = st.columns(2)
    precedent = col_retour.button("← Précédent", use_container_width=True)
    suivant = col_suivant.button("Suivant →", type="primary", use_container_width=True, disabled=not peut_continuer)
    if not peut_continuer:
        st.info(message)
    return precedent, suivant
