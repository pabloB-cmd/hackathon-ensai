"""Grandes cartes de choix — propriétaire : Charles.

Affichage commun à toutes les questions à choix du questionnaire (présentation + QCM) :
un bouton pleine largeur par option, hauteur automatique, texte jamais coupé (CSS dans app/style.py,
conteneurs choix_cartes_*). 2 colonnes si toutes les réponses sont courtes, 1 colonne dès qu'une
réponse dépasse LONGUEUR_UNE_COLONNE caractères (sauf colonnes= imposé). Option choisie : « primary »
avec une coche.
La réponse est écrite dans stockage[cle_reponse] (st.session_state par défaut, ou le dict du profil) :
mêmes valeurs qu'un st.radio / st.selectbox (choix unique) ou qu'un st.multiselect / st.pills
(liste, dans l'ordre des options).
"""

import re

import streamlit as st

LONGUEUR_UNE_COLONNE = 45  # au-delà, la question passe en 1 colonne pleine largeur


def nb_colonnes(options) -> int:
    return 1 if any(len(str(o)) > LONGUEUR_UNE_COLONNE for o in options) else 2


def _choisir(stockage, cle_reponse, options, option, multiple, quand_change):
    avant = stockage.get(cle_reponse)
    if multiple:
        actuel = set(avant or [])
        actuel ^= {option}  # clic : coche ou décoche
        stockage[cle_reponse] = [o for o in options if o in actuel]
    else:
        stockage[cle_reponse] = option
    if quand_change and stockage[cle_reponse] != avant:
        quand_change()


def choix_cartes(cle_reponse, options, multiple=False, prefixe_boutons="", stockage=None, max_choix=None,
                 colonnes=None, quand_change=None):
    """Une carte cliquable par option. Renvoie la réponse actuelle.

    max_choix : choix multiple limité (les autres cartes sont grisées une fois le maximum atteint).
    quand_change : fonction appelée quand la réponse change (ex. effacer les sous-réponses).
    """
    stockage = st.session_state if stockage is None else stockage
    options = list(options)
    reponse = stockage.get(cle_reponse)
    choisies = list(reponse or []) if multiple else [reponse]
    plein = multiple and max_choix is not None and len(choisies) >= max_choix
    propre = re.sub(r"[^0-9A-Za-z_-]", "_", str(cle_reponse))
    nb = colonnes or nb_colonnes(options)
    moitie = (len(options) + 1) // 2
    with st.container(key=f"choix_cartes_{propre}"):
        if nb == 2:
            zones = zip(st.columns(2, gap="small"), [options[:moitie], options[moitie:]])
        else:
            zones = [(st.container(), options)]
        for zone, morceau in zones:
            for option in morceau:
                choisi = option in choisies
                zone.button(option, key=f"{prefixe_boutons}{propre}_{options.index(option)}",
                            use_container_width=True, type="primary" if choisi else "secondary",
                            icon=":material/check_circle:" if choisi else None, disabled=plein and not choisi,
                            on_click=_choisir, args=(stockage, cle_reponse, options, option, multiple, quand_change))
    return stockage.get(cle_reponse)
