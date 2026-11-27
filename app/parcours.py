"""Écrans Métiers du domaine → Fiche métier → Formation — propriétaire : Pablo.

Classement : engine/metiers.py (fonctions de Charles + ajouts). Mise en forme : engine/parcours.py.
Les réponses aux 5 questionnaires facultatifs ne font que réordonner (HYPOTHÈSE, pas un verdict).
"""

import streamlit as st

from app.navigation import aller_a
from app.style import emoji_domaine
from engine.colonnes import A_COMPLETER
from engine.metiers import (
    fiche_metier, formations_du_metier, etablissements, message_metiers, metiers_du_domaine, source_metiers,
)
from engine.parcours import (
    SOURCE_METIERS, ce_que_tu_fais, chiffres_metier, duree_filiere, marche_metier, nom_filiere,
    nom_type_formation, ou_a_completer, phrase, taux_acces,
)
from engine.profil import charger_domaines
from engine.questionnaires import reponses_depuis

PAR_PAGE = 12
NB_COLONNES = 3
MESSAGE_ORDRE = ("Ordre selon tes réponses aux questionnaires facultatifs (méthode de l'équipe, HYPOTHÈSE) : "
                 "des pistes, pas un verdict.")
MESSAGE_SANS_QCM = ("Ordre alphabétique. Remplis les questionnaires du menu à gauche pour voir d'abord "
                    "ce qui te ressemble.")
SOURCE_FORMATIONS = "RÉEL · Parcoursup 2025 (MESR)."


@st.cache_data
def _domaines():
    return charger_domaines()


def _reponses():
    return reponses_depuis(st.session_state)


def _pourquoi(raisons, notes, maxi=3):
    if raisons:
        st.caption("💡 Pourquoi on te propose ça : " + " · ".join(raisons[:maxi]))
    for note in notes:
        st.caption(f"⚠️ {note}")


def _voir_plus(cle):
    """Nombre d'éléments affichés (augmenté par le bouton « Voir plus »)."""
    return st.session_state.setdefault(cle, PAR_PAGE)


def _bouton_voir_plus(cle, nb, total):
    if nb < total and st.button(f"Voir plus ({total - nb} autres)", key=f"plus_{cle}"):
        st.session_state[cle] = nb + PAR_PAGE
        st.rerun()


def _grille(elements, afficher):
    for debut in range(0, len(elements), NB_COLONNES):
        colonnes = st.columns(NB_COLONNES)
        for col, element in zip(colonnes, elements[debut:debut + NB_COLONNES]):
            with col.container(border=True):
                afficher(element)


# --- Métiers du domaine ------------------------------------------------------------------------

def ecran_metiers():
    id_domaine = st.session_state.get("domaine_choisi")
    domaines = _domaines()
    ligne = domaines[domaines["id"] == id_domaine]
    if st.button("← Mes 3 domaines"):
        aller_a("resultat")
    if ligne.empty:
        st.title("Métiers d'un domaine")
        st.info("Choisis d'abord un domaine dans « Mes 3 domaines ».")
        return
    domaine = ligne.iloc[0]
    st.title(f"{emoji_domaine(domaine)} Métiers : {domaine['nom']}")

    if message_metiers():
        st.warning(f"Liste des métiers : {message_metiers()}.")
        return
    metiers = metiers_du_domaine(_reponses(), id_domaine)
    if not metiers:
        st.info(f"Aucun métier n'est encore relié à ce domaine : {A_COMPLETER}.")
        return
    joue = any(m["raisons"] for m in metiers)
    st.caption(f"{len(metiers)} métiers. " + (MESSAGE_ORDRE if joue else MESSAGE_SANS_QCM))

    cle = f"nb_metiers_{id_domaine}"
    nb = _voir_plus(cle)

    def carte(m):
        st.markdown(f"**{m['metier']}**")
        if m.get("secondaire"):
            st.caption("Touche aussi ce domaine")
        st.write(phrase(m["description"]))
        _pourquoi(m["raisons"], m["notes"])
        if st.button("Voir la fiche →", key=f"fiche_{m['id_metier']}", use_container_width=True):
            st.session_state["metier_choisi"] = m["id_metier"]
            aller_a("fiche_metier")

    _grille(metiers[:nb], carte)
    _bouton_voir_plus(cle, nb, len(metiers))
    st.caption(source_metiers() + " · Métiers et domaines : fichier de l'équipe (HYPOTHÈSE).")


# --- Fiche métier ------------------------------------------------------------------------------

def ecran_fiche_metier():
    reponses = _reponses()
    metier = fiche_metier(st.session_state.get("metier_choisi") or "", reponses)
    if st.button("← Métiers du domaine"):
        aller_a("metiers")
    if metier is None:
        st.title("Fiche métier")
        st.info("Choisis d'abord un métier dans la liste.")
        return
    st.title(metier["metier"])
    _pourquoi(metier["raisons"], metier["notes"])

    for col, chiffre in zip(st.columns(3), chiffres_metier(metier)):
        with col.container(border=True):
            st.metric(chiffre["titre"], chiffre["valeur"])
            st.caption(chiffre["source"])

    st.subheader("Ce que tu fais")
    for puce in ce_que_tu_fais(metier):
        st.markdown(f"- {puce}")
    lien = metier["lien_onisep"]
    st.caption(SOURCE_METIERS + (f" · [Lire la fiche complète]({lien})" if lien else ""))

    st.subheader("Le marché du travail")
    for titre, texte in marche_metier(metier):
        st.markdown(f"**{titre} :** {texte}")
    st.caption(SOURCE_METIERS)

    st.subheader("Les formations pour y arriver")
    types = metier.get("types_formations") or []
    if types:
        st.markdown("**Types de formation :** " + ", ".join(nom_type_formation(t) for t in types))
        st.caption(SOURCE_METIERS)
    formations = formations_du_metier(metier["id_metier"], reponses)
    if not formations:
        st.info(f"Formations Parcoursup précises (établissements) : {A_COMPLETER}. "
                "Le lien entre ces types de formation et Parcoursup reste à faire.")
        return
    joue = any(f["raisons"] for f in formations)
    st.caption(f"{len(formations)} formations. " + (MESSAGE_ORDRE if joue else MESSAGE_SANS_QCM.replace(
        "Ordre alphabétique", "Ordre alphabétique des formations")))

    cle = f"nb_formations_{metier['id_metier']}"
    nb = _voir_plus(cle)

    def carte(f):
        st.markdown(f"**{f['formation']}**")
        details = [nom_filiere(f["type"])]
        if f["proximite"]:
            details.append(f"la plus proche : {f['proximite']}")
        st.caption(" · ".join(details))
        _pourquoi(f["raisons"], f["notes"])
        if st.button("Voir la formation →", key=f"formation_{f['cod_aff_form']}", use_container_width=True):
            st.session_state["formation_choisie"] = f["formation"]
            aller_a("etablissements")

    _grille(formations[:nb], carte)
    _bouton_voir_plus(cle, nb, len(formations))
    st.caption(SOURCE_FORMATIONS)


# --- Formation : liste des établissements -------------------------------------------------------

def ecran_formation():
    libelle = st.session_state.get("formation_choisie")
    if st.button("← Fiche métier"):
        aller_a("fiche_metier")
    lignes = etablissements(libelle, _reponses()) if libelle else []
    if not lignes:
        st.title("Formation")
        st.info(f"Choisis d'abord une formation dans une fiche métier. Établissements : {A_COMPLETER}.")
        return
    st.title(libelle)
    types = sorted({l["type"] for l in lignes if l["type"]})
    duree, etiquette_duree = duree_filiere(types[0]) if len(types) == 1 else (A_COMPLETER, "")
    for col, (titre, valeur, source) in zip(st.columns(3), [
        ("Type", ", ".join(nom_filiere(t) for t in types) or A_COMPLETER, "RÉEL · Parcoursup 2025"),
        ("Durée", duree, etiquette_duree or "Durée : information non disponible"),
        ("Taux d'accès", taux_acces(lignes), "RÉEL · Parcoursup 2025, selon l'établissement"),
    ]):
        with col.container(border=True):
            st.metric(titre, valeur)
            st.caption(source)

    st.subheader(f"Où la suivre ({len(lignes)} établissement{'s' if len(lignes) > 1 else ''})")
    joue = any(l["raisons"] for l in lignes)
    st.caption(MESSAGE_ORDRE if joue else "Ordre alphabétique.")
    tableau = [{
        "Établissement": ou_a_completer(l["etablissement"]),
        "Ville": ou_a_completer(l["ville"]),
        "Département": ou_a_completer(l["departement"]),
        "Proximité": l["proximite"] or A_COMPLETER,
        "Taux d'accès (%)": ou_a_completer(l["taux_acces"]),
        "Apprentissage": ou_a_completer(l["apprentissage"]),
        "Pourquoi on te propose ça": " · ".join(l["raisons"] + l["notes"]),
        "Fiche Parcoursup": l["lien_parcoursup"] or None,
    } for l in lignes]
    st.dataframe(tableau, hide_index=True, use_container_width=True, column_config={
        "Fiche Parcoursup": st.column_config.LinkColumn("Fiche Parcoursup", display_text="Ouvrir"),
    })
    st.caption("Distance en km : information non disponible (on ne connaît que ton département, "
               "jamais ton adresse). " + SOURCE_FORMATIONS)
