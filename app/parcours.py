"""Écrans Métiers du domaine → Fiche métier → Formation — propriétaire : Pablo (refonte visuelle : Charles).

Classement : engine/metiers.py (fonctions de Charles + ajouts). Mise en forme : engine/parcours.py.
Les réponses au QCM général et au bloc « Lieu » ne font que réordonner (HYPOTHÈSE, pas un verdict).
Fiche métier : 10 formations au plus (une ligne par intitulé, avec son nombre d'établissements).
Établissements : seulement si le département est indiqué dans le bloc « Lieu ».
"""

import html

import streamlit as st

from app.navigation import aller_a
from app.qcm import MESSAGE_LIEU, bloc_lieu
from app.style import carte as carte_style, emoji_domaine, etiquettes
from engine.colonnes import A_COMPLETER
from engine.metiers import (
    DUREE_NON_RENSEIGNEE,
    charger_donnees, fiche_metier, formations_du_metier, etablissements, message_metiers, metiers_du_domaine,
    source_metiers,
)
from engine.score_metiers import classer, rangs_salaires
from engine.parcours import (
    SOURCE_METIERS, ce_que_tu_fais, chiffres_metier, duree_filiere, marche_metier, nom_filiere,
    nom_type_formation, ou_a_completer, phrase, taux_acces,
)
from engine.precisions import CLE_DETAIL, formations_suivies
from engine.profil import OUI, calculer_scores, charger_cartes, charger_domaines
from engine.questionnaires import reponses_depuis
from engine.questionnaires.lieu import filtrer_etablissements, formations_equivalentes, lieu_rempli
from engine.types_formations import ETIQUETTE_LIEN

PAR_PAGE_METIERS = 10  # Top 10, puis « Voir plus »
MAX_FORMATIONS = 10  # formations affichées par métier (sans « Voir plus »)
NB_COLONNES = 3
MESSAGE_ORDRE_METIERS = ("Classés selon ton swipe et tes réponses (méthode de l'équipe, HYPOTHÈSE) : "
                         "des pistes, pas un verdict.")
MESSAGE_ORDRE = ("Ordre selon tes réponses (méthode de l'équipe, HYPOTHÈSE) : "
                 "des pistes, pas un verdict.")
MESSAGE_SANS_QCM = ("Ordre alphabétique. Réponds aux questions sur toi (après le quiz de présentation) "
                    "pour voir d'abord ce qui te ressemble.")
SOURCE_FORMATIONS = "RÉEL · Parcoursup 2025 (MESR)."


@st.cache_data
def _domaines():
    return charger_domaines()


@st.cache_data
def _cartes():
    return charger_cartes()


@st.cache_data
def _rangs_salaires():
    return rangs_salaires(charger_donnees()["metiers"])


def _scores_swipe():
    """Profil RIASEC du quiz ; sans aucun 👍, pas de profil (même règle que les résultats)."""
    reponses = st.session_state.get("reponses", {})
    return calculer_scores(reponses, _cartes()) if OUI in reponses.values() else {}


def _reponses():
    return reponses_depuis(st.session_state)


def _pourquoi(raisons, notes, maxi=3):
    if raisons:
        st.caption("💡 Pourquoi on te propose ça : " + " · ".join(raisons[:maxi]))
    for note in notes:
        st.caption(f"⚠️ {note}")


def _grille(elements, afficher, cle):
    """Cartes en grille ; cle(element) donne une clé unique (style « carte » au survol)."""
    for debut in range(0, len(elements), NB_COLONNES):
        colonnes = st.columns(NB_COLONNES)
        for col, element in zip(colonnes, elements[debut:debut + NB_COLONNES]):
            with col:
                with carte_style(cle(element), survol=True):
                    afficher(element)


def _titre_carte(texte):
    st.markdown(f'<p class="titre-carte">{html.escape(str(texte))}</p>', unsafe_allow_html=True)


def _statut(statut):
    """« Public » / « Privé » d'après la colonne statut de formations.csv ; sinon vide."""
    s = str(statut or "").lower()
    return "Public" if "pub" in s else "Privé" if "priv" in s else ""


def _etiquettes_formation(f):
    """Filière, durée, public/privé, apprentissage. Public/privé et apprentissage seulement quand
    l'intitulé n'a qu'un établissement (sinon ils varient d'un établissement à l'autre)."""
    duree, _ = duree_filiere(f["type"])
    elements = [(nom_filiere(f["type"]), "violet")]
    if duree != A_COMPLETER:
        elements.append((duree, "corail"))
    nb = f.get("nb_etablissements_metier", 1)
    if nb == 1:
        elements.append((_statut(f.get("statut")), "neutre"))
        if str(f.get("apprentissage", "")).strip().lower() == "oui":
            elements.append(("Apprentissage possible", "vert"))
    else:
        elements.append((f"{nb} établissements", "neutre"))
    return etiquettes(elements)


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
    reponses = _reponses()
    metiers = metiers_du_domaine(reponses, id_domaine)
    if not metiers:
        st.info(f"Aucun métier n'est encore relié à ce domaine : {A_COMPLETER}.")
        return
    suivies = formations_suivies(st.session_state.get(CLE_DETAIL),
                                 st.session_state.get("profil", {}).get("objectif"))
    metiers = classer(metiers, reponses, _scores_swipe(), dict(zip(domaines["id"], domaines["codes_riasec"])),
                      _rangs_salaires(), suivies=suivies)
    joue = any(m["pourquoi"] for m in metiers)
    st.caption(f"{len(metiers)} métiers. " + (MESSAGE_ORDRE_METIERS if joue else MESSAGE_SANS_QCM))

    cle = f"nb_metiers_{id_domaine}"
    nb = st.session_state.setdefault(cle, PAR_PAGE_METIERS)

    def carte(m):
        _titre_carte(m["metier"])
        elements = [(domaine["nom"], "violet")]
        if m.get("secondaire"):
            elements = [("Touche aussi ce domaine", "neutre")]
        if m.get("duree") and m["duree"] != DUREE_NON_RENSEIGNEE:
            elements.append((m["duree"], "corail"))
        st.markdown(etiquettes(elements), unsafe_allow_html=True)
        st.write(phrase(m["description"]))
        if m["pourquoi"]:
            st.caption(f"💡 Pourquoi : {m['pourquoi']}")
        for note in m["notes"]:
            st.caption(f"⚠️ {note}")
        if st.button("Voir la fiche →", key=f"fiche_{m['id_metier']}", use_container_width=True):
            st.session_state["metier_choisi"] = m["id_metier"]
            aller_a("fiche_metier")

    _grille(metiers[:nb], carte, lambda m: f"metier_{m['id_metier']}")
    if nb < len(metiers) and st.button(f"Voir plus ({len(metiers) - nb} autres)", key=f"plus_{cle}"):
        st.session_state[cle] = nb + PAR_PAGE_METIERS
        st.rerun()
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
        with col, carte_style(f"chiffre_{chiffre['titre']}"):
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
        st.info("Formations Parcoursup précises (établissements) : information non disponible "
                "(ex. CAP et bac pro, qui ne passent pas par Parcoursup).")
        return
    lieu_ok = bloc_lieu()
    st.caption(ETIQUETTE_LIEN + ". Formations : " + SOURCE_FORMATIONS)
    joue = any(f["raisons"] for f in formations)
    total = len(formations)
    formations = formations[:MAX_FORMATIONS]
    debut = (f"Les {len(formations)} premières formations sur {total}. " if total > len(formations)
             else f"{total} formation{'s' if total > 1 else ''}. ")
    st.caption(debut + "Une ligne par formation, même si plusieurs établissements la proposent. "
               + (MESSAGE_ORDRE if joue else MESSAGE_SANS_QCM.replace(
                   "Ordre alphabétique", "Ordre alphabétique des formations")))
    if not lieu_ok:
        st.info(MESSAGE_LIEU + " (bloc « Où veux-tu étudier ? » ci-dessus).")

    def carte(f):
        _titre_carte(f["formation"])
        st.markdown(_etiquettes_formation(f), unsafe_allow_html=True)
        if f["proximite"]:
            st.caption(f"📍 La plus proche : {f['proximite']}")
        _pourquoi(f["raisons"], f["notes"])
        if lieu_ok and st.button("Voir les établissements →", key=f"formation_{f['cod_aff_form']}",
                                 use_container_width=True):
            st.session_state["formation_choisie"] = f["formation"]
            aller_a("etablissements")

    _grille(formations, carte, lambda f: f"formation_{f['cod_aff_form']}")
    st.caption(SOURCE_FORMATIONS)


# --- Formation : liste des établissements -------------------------------------------------------

def ecran_formation():
    libelle = st.session_state.get("formation_choisie")
    if st.button("← Fiche métier"):
        aller_a("fiche_metier")
    if not lieu_rempli(st.session_state):
        st.title(libelle or "Formation")
        st.info(MESSAGE_LIEU + ".")
        bloc_lieu()
        if lieu_rempli(st.session_state):
            st.rerun()
        return
    reponses = _reponses()
    lignes = etablissements(libelle, reponses) if libelle else []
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
        with col, carte_style(f"chiffre_{titre}"):
            st.metric(titre, valeur)
            st.caption(source)

    lignes, masques = filtrer_etablissements(lignes, reponses)
    st.subheader(f"Où la suivre ({len(lignes)} établissement{'s' if len(lignes) > 1 else ''})")
    joue = any(l["raisons"] for l in lignes)
    st.caption(MESSAGE_ORDRE if joue else "Les plus proches d'abord (département, région), puis ordre alphabétique.")
    if masques:
        st.caption(f"📍 {masques} établissement{'s' if masques > 1 else ''} plus loin masqué"
                   f"{'s' if masques > 1 else ''} (trajet ou région que tu as indiqués). "
                   "Change tes réponses dans « Où veux-tu étudier ? » pour les voir.")
    tableau = [{
        "Établissement": ou_a_completer(l["etablissement"]),
        "Ville": ou_a_completer(l["ville"]),
        "Département": ou_a_completer(l["departement"]),
        "Proximité": l["proximite"] or A_COMPLETER,
        "Taux d'accès (%)": ou_a_completer(l["taux_acces"]),
        "Apprentissage": ou_a_completer(l["apprentissage"]),
        "Fiche Parcoursup": l["lien_parcoursup"] or None,
    } for l in lignes]
    st.dataframe(tableau, hide_index=True, use_container_width=True, column_config={
        "Fiche Parcoursup": st.column_config.LinkColumn("Fiche Parcoursup", display_text="Ouvrir"),
    })
    st.caption("Distance en km : information non disponible (on ne connaît que ton département, "
               "jamais ton adresse). " + SOURCE_FORMATIONS)
    _formations_equivalentes(libelle, reponses)
    bloc_lieu()


def _formations_equivalentes(libelle, reponses):
    """Formation absente du département + « Oui » à geo_equivalent_ailleurs → formations équivalentes."""
    equivalentes = formations_equivalentes(libelle, reponses)
    if not equivalentes:
        return
    st.subheader("Formations équivalentes, les plus proches d'abord")
    st.caption("Cette formation n'existe pas dans ton département : voici des formations du même type et "
               "de la même filière (Parcoursup 2025, RÉEL ; équivalence : HYPOTHÈSE de l'équipe).")
    st.dataframe([{
        "Formation": ou_a_completer(e["formation"]),
        "Établissement": ou_a_completer(e["etablissement"]),
        "Ville": ou_a_completer(e["ville"]),
        "Département": ou_a_completer(e["departement"]),
        "Proximité": e["proximite"] or A_COMPLETER,
        "Fiche Parcoursup": e["lien_parcoursup"] or None,
    } for e in equivalentes], hide_index=True, use_container_width=True, column_config={
        "Fiche Parcoursup": st.column_config.LinkColumn("Fiche Parcoursup", display_text="Ouvrir"),
    })
