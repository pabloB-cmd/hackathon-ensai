"""Écran « Mes opportunités » — propriétaire : Pablo.

Pistes tirées uniquement de data/dispositifs.csv, déclenchées par les réponses aux questionnaires.
Jamais « tu as droit à » : chaque piste est « À vérifier ».
"""

import streamlit as st

from app.navigation import libelle_retour, revenir
from app.style import carte
from engine.affiner import TERMINE
from engine.opportunites import A_COMPLETER, charger_dispositifs, pistes_par_bloc
from engine.questionnaires import reponses_depuis
from engine.questionnaires.commun import joindre

ICONES_BLOCS = {"Aides financières": "💶", "Accompagnement": "🤝", "Découvrir avant de choisir": "🔎"}


@st.cache_data
def dispositifs():
    return charger_dispositifs()


def un_questionnaire_termine() -> bool:
    return TERMINE in st.session_state.get("sections_profil", {}).values()


def _afficher_piste(piste):
    with carte(f"piste_{piste['nom']}"):
        st.markdown(f"**{piste['nom']}** "
                    f'<span class="badge-hypothese">À VÉRIFIER</span>', unsafe_allow_html=True)
        st.write(piste["description_courte"])
        st.markdown(f"*Pourquoi cette piste ?* Parce que tu as dit que {joindre(piste['raisons'])}.")
        st.markdown(f"Pour qui : {piste['pour_qui']}")
        st.markdown(f"Lien officiel : {piste['lien_officiel']}")
        st.caption(f"Vérifié le : {piste['date_verification']} · {piste['etiquette']} · "
                   "Vérifie ton éligibilité sur le site officiel.")


def ecran_opportunites():
    st.title("✨ Mes opportunités")
    st.info("Des pistes à explorer selon tes réponses, pas une promesse : vérifie toujours sur le site "
            "officiel. L'appli ne fait aucune recherche sur internet, elle n'utilise que des fichiers sourcés.")
    if not un_questionnaire_termine():
        st.warning("Termine au moins un questionnaire du menu à gauche pour voir tes opportunités.")
    else:
        df = dispositifs()
        if df.empty:
            st.warning(f"La liste des dispositifs n'est pas encore disponible ({A_COMPLETER}).")
        blocs = pistes_par_bloc(reponses_depuis(st.session_state), df)
        if not blocs and not df.empty:
            st.success("D'après tes réponses, aucune piste particulière ne s'affiche. "
                       "Les questionnaires « Ressources et contraintes » et « Ambitions et objectifs » "
                       "sont ceux qui déclenchent le plus de pistes.")
        for bloc, pistes in blocs.items():
            st.header(f"{ICONES_BLOCS.get(bloc, '')} {bloc}")
            for piste in pistes:
                _afficher_piste(piste)
    if st.button(libelle_retour(), type="primary"):
        revenir()
