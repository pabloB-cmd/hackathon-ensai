"""« Trouver une école près de chez moi » — propriétaire : Charles.

Questionnaire de localisation, une question par écran, même mise en forme que le quiz
(app/questionnaire_continu.py : titre de question, cartes, « Suivant » grisé + message), toutes obligatoires.
Accessible seulement quand le quiz de présentation est fini ET qu'au moins 10 cartes ont été swipées.
Jamais d'adresse : département, puis ville (communes présentes dans Parcoursup ; pour Paris, le
département suffit et Lyon / Marseille sont regroupées sans arrondissement).
Clés de Pablo gardées : geo_departement, geo_rester_parents (« Oui » / « Non »), geo_temps_trajet_max,
geo_equivalent_ailleurs. Nouvelles clés : geo_ville, geo_domicile, geo_logement, geo_bu, geo_distance_max.
"""

import streamlit as st

from app.choix_cartes import choix_cartes
from app.navigation import aller_a
from app.questionnaire_continu import pied, titre_question
from app.style import carte
from engine.localisation import BU, VILLE_SEULE, distance_preremplie, villes_du_departement
from engine.profil import SEUIL_FIABLE, cartes_comptees
from engine.questionnaires.geographie import TRAJETS, departements
from engine.questionnaires.lieu import NON, OUI

TITRE_BLOC = "Trouver une école près de chez moi"
MESSAGE_REMPLIR = "Remplis « Trouver une école près de chez moi » pour voir les établissements"
MESSAGE_BLOQUE = "Termine le quiz et swipe au moins 10 cartes"
CLE_INDEX = "lieu_index"
RESTER, QUITTER = "Rester chez mes parents", "Quitter le domicile familial"
LOUER, CROUS = "J'ai les moyens de louer un logement", "J'ai besoin d'un logement étudiant (CROUS)"

QUESTIONS = [
    {"cle": "geo_departement", "texte": "Ton département", "type": "liste"},
    {"cle": "geo_ville", "texte": "Ta ville", "type": "ville"},
    {"cle": "geo_domicile", "texte": "Veux-tu rester vivre chez tes parents ou quitter le domicile familial ?",
     "options": [RESTER, QUITTER]},
    {"cle": "geo_logement", "texte": "Si tu pars : as-tu les moyens de louer un logement, ou as-tu besoin "
                                     "d'un logement étudiant (CROUS) ?", "options": [LOUER, CROUS]},
    {"cle": "geo_temps_trajet_max", "texte": "Combien de temps de transport es-tu prêt à faire ?", "options": TRAJETS},
    {"cle": "geo_bu", "texte": "Cherches-tu un établissement avec une bibliothèque universitaire à proximité ?",
     "options": list(BU)},
    {"cle": "geo_equivalent_ailleurs",
     "texte": "Si une formation n'existe pas près de chez toi, veux-tu voir des formations équivalentes ?",
     "options": [OUI, NON]},
]


def accessible(etat) -> bool:
    """Quiz de présentation terminé ET au moins 10 cartes swipées (⏭ = demi-carte)."""
    return bool(etat.get("presentation_finie")) and cartes_comptees(etat.get("reponses", {}) or {}) >= SEUIL_FIABLE


def questions_affichees(etat) -> list[dict]:
    """Ville seulement hors Paris ; logement seulement si l'élève quitte le domicile familial."""
    qs = []
    for q in QUESTIONS:
        if q["cle"] == "geo_ville" and etat.get("geo_departement") in VILLE_SEULE:
            continue
        if q["cle"] == "geo_logement" and etat.get("geo_domicile") != QUITTER:
            continue
        qs.append(q)
    return qs


def _options(q, etat):
    if q.get("type") == "liste":
        return departements()
    if q.get("type") == "ville":
        return villes_du_departement(etat.get("geo_departement"))
    return q["options"]


def _valide(q, etat) -> bool:
    return etat.get(q["cle"]) in _options(q, etat)


def lieu_complet(etat) -> bool:
    return all(_valide(q, etat) for q in questions_affichees(etat))


def _liste(q, options):
    """Liste avec recherche ; la réponse est gardée dans st.session_state[q["cle"]]."""
    cle_widget = f"w_lieu_{q['cle']}"
    valeur = st.session_state.get(q["cle"])
    if cle_widget not in st.session_state or st.session_state[cle_widget] not in options:
        st.session_state[cle_widget] = valeur if valeur in options else None
    choix = st.selectbox(q["texte"], options, key=cle_widget, label_visibility="collapsed",
                         placeholder="Tape pour chercher…")
    if choix != valeur:
        st.session_state[q["cle"]] = choix
        if q["cle"] == "geo_departement":  # nouveau département : la ville repart de zéro
            st.session_state.pop("geo_ville", None)
            st.session_state.pop("w_lieu_geo_ville", None)


def _enregistrer_derives():
    """Clé de Pablo (geo_rester_parents « Oui » / « Non ») et filtre de distance prérempli."""
    domicile = st.session_state.get("geo_domicile")
    if domicile:
        st.session_state["geo_rester_parents"] = OUI if domicile == RESTER else NON
    st.session_state["geo_distance_max"] = distance_preremplie(st.session_state)


def ecran_lieu():
    st.title(TITRE_BLOC)
    if not accessible(st.session_state):
        st.info(MESSAGE_BLOQUE + ".")
        return
    qs = questions_affichees(st.session_state)
    index = min(max(st.session_state.get(CLE_INDEX, 0), 0), len(qs))
    if index == len(qs):  # questionnaire fini
        st.success("C'est noté : les établissements sont triés par distance depuis chez toi.")
        formation = st.session_state.get("formation_choisie")
        if formation and st.button(f"Voir les établissements : {formation}", type="primary"):
            aller_a("etablissements")
        if not formation and st.button("Mes pistes", type="primary"):
            aller_a("resultat")
        if st.button("Modifier mes réponses"):
            st.session_state[CLE_INDEX] = 0
            st.rerun()
        return
    q = qs[index]
    st.progress(index / len(qs), text=f"Question {index + 1} / {len(qs)}")
    with carte("lieu"):
        titre_question(q["texte"])
        options = _options(q, st.session_state)
        if q.get("type") in ("liste", "ville"):
            _liste(q, options)
        else:
            choix_cartes(q["cle"], options, prefixe_boutons="w_lieu_")
    precedent, suivant = pied(_valide(q, st.session_state))
    if precedent and index > 0:
        st.session_state[CLE_INDEX] = index - 1
        st.rerun()
    if suivant:
        st.session_state[CLE_INDEX] = index + 1
        _enregistrer_derives()
        st.rerun()


def ouvrir_depuis_le_menu():
    """Bouton de la barre latérale : le questionnaire de localisation."""
    aller_a("lieu")
