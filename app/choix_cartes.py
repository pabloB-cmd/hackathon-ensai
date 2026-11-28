"""Grandes cartes de choix en 2 colonnes — propriétaire : Charles.

Même rendu que « Ce que tu cherches » du quiz de présentation (app/main.py, page_objectif) :
2 colonnes (st.columns(2, gap="large")), un bouton pleine largeur par option, l'option choisie en
« primary » avec une coche. La CSS est commune (app/style.py : conteneurs choix_objectif et choix_cartes_*).
La réponse est écrite dans st.session_state[cle_reponse] : même clé et mêmes valeurs qu'un st.radio
(choix unique) ou qu'un st.pills multiple (liste, dans l'ordre des options).
"""

import re

import streamlit as st


def _choisir(cle_reponse, options, option, multiple):
    if not multiple:
        st.session_state[cle_reponse] = option
        return
    actuel = set(st.session_state.get(cle_reponse) or [])
    actuel ^= {option}  # clic : coche ou décoche
    st.session_state[cle_reponse] = [o for o in options if o in actuel]


def choix_cartes(cle_reponse, options, multiple=False, prefixe_boutons=""):
    """Une grande carte cliquable par option, en 2 colonnes. Renvoie la réponse actuelle."""
    options = list(options)
    reponse = st.session_state.get(cle_reponse)
    moitie = (len(options) + 1) // 2
    propre = re.sub(r"[^0-9A-Za-z_-]", "_", str(cle_reponse))
    with st.container(key=f"choix_cartes_{propre}"):
        for colonne, morceau in zip(st.columns(2, gap="large"), [options[:moitie], options[moitie:]]):
            for option in morceau:
                choisi = option in (reponse or []) if multiple else reponse == option
                colonne.button(option, key=f"{prefixe_boutons}{propre}_{options.index(option)}",
                               use_container_width=True, type="primary" if choisi else "secondary",
                               icon=":material/check_circle:" if choisi else None,
                               on_click=_choisir, args=(cle_reponse, options, option, multiple))
    return st.session_state.get(cle_reponse)
