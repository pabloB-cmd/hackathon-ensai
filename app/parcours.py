"""Écrans Métiers du domaine → Fiche métier → Formation — propriétaire : Pablo (refonte visuelle : Charles).

Classement : engine/metiers.py (fonctions de Charles + ajouts) et engine/score_metiers.py.
% de compatibilité : engine/compatibilite.py (HYPOTHÈSE). Mise en forme : engine/parcours.py.
- Métiers : 10 au plus, liste verticale de blocs (nom, une phrase, %), triés par compatibilité.
- Fiche métier : un paragraphe de présentation, puis les détails (salaire, emploi, évolution),
  puis 10 formations au plus (une par intitulé, sans doublon) et le bloc « Lieu ».
- Établissements : 10 au plus, les plus proches d'abord (km), seulement si le bloc Lieu est complet.
Les réponses ne font que réordonner (HYPOTHÈSE, pas un verdict).
"""

import html

import streamlit as st

from app.bloc_lieu import MESSAGE_LIEU, bloc_lieu
from app.navigation import aller_a
from app.style import carte as carte_style, emoji_domaine, etiquettes
from engine.colonnes import A_COMPLETER, M_DESCRIPTION, M_QUOTIDIEN
from engine.compatibilite import ETIQUETTE as ETIQUETTE_COMPATIBILITE, pourcentages_metiers
from engine.distance import texte_distance
from engine.metiers import (
    DUREE_NON_RENSEIGNEE,
    charger_donnees, fiche_metier, formations_du_metier, etablissements, message_metiers, metiers_du_domaine,
    source_metiers,
)
from engine.score_metiers import classer, rangs_salaires
from engine.parcours import (
    SOURCE_METIERS, chiffres_metier, duree_filiere, marche_metier, nom_filiere,
    nom_type_formation, ou_a_completer, phrase, taux_acces,
)
from engine.precisions import CLE_DETAIL, formations_suivies
from engine.profil import OUI, calculer_scores, charger_cartes, charger_domaines
from engine.questionnaires import lieu, reponses_depuis
from engine.questionnaires.lieu import ajouter_distances, filtrer_etablissements, formations_equivalentes
from engine.types_formations import ETIQUETTE_LIEN

MAX_METIERS = 10  # métiers affichés par domaine
MAX_FORMATIONS = 10  # formations affichées par métier
MAX_ETABLISSEMENTS = 10  # établissements affichés par formation
NB_COLONNES = 3
MESSAGE_ORDRE_METIERS = ("Classés par compatibilité selon ton swipe et tes réponses (méthode de l'équipe, "
                         "HYPOTHÈSE) : des pistes, pas un verdict.")
MESSAGE_ORDRE = ("Ordre selon tes réponses (méthode de l'équipe, HYPOTHÈSE) : "
                 "des pistes, pas un verdict.")
MESSAGE_SANS_REPONSE = ("Ordre alphabétique. Réponds aux questions du quiz de départ pour voir d'abord "
                        "ce qui te ressemble.")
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


def _badge_pourcentage(pourcentage):
    st.markdown(f'<div class="badge-pourcentage"><span>{pourcentage} %</span>'
                f'<small>compatible</small></div>', unsafe_allow_html=True)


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

def metiers_classes(id_domaine):
    """Métiers du domaine avec leur % de compatibilité, du plus haut au plus bas (10 au plus)."""
    domaines = _domaines()
    reponses = _reponses()
    metiers = metiers_du_domaine(reponses, id_domaine)
    suivies = formations_suivies(st.session_state.get(CLE_DETAIL),
                                 st.session_state.get("profil", {}).get("objectif"))
    metiers = classer(metiers, reponses, _scores_swipe(), dict(zip(domaines["id"], domaines["codes_riasec"])),
                      _rangs_salaires(), suivies=suivies)
    part = st.session_state.get("pourcentages_domaines", {}).get(id_domaine)
    return pourcentages_metiers(metiers, part)


def ecran_metiers():
    id_domaine = st.session_state.get("domaine_choisi")
    domaines = _domaines()
    ligne = domaines[domaines["id"] == id_domaine]
    if st.button("← Mes domaines"):
        aller_a("resultat")
    if ligne.empty:
        st.title("Métiers d'un domaine")
        st.info("Choisis d'abord un domaine dans « Mes domaines ».")
        return
    domaine = ligne.iloc[0]
    st.title(f"{emoji_domaine(domaine)} Métiers : {domaine['nom']}")

    if message_metiers():
        st.warning(f"Liste des métiers : {message_metiers()}.")
        return
    metiers = metiers_classes(id_domaine)
    if not metiers:
        st.info(f"Aucun métier n'est encore relié à ce domaine : {A_COMPLETER}.")
        return
    joue = any(m["pourquoi"] for m in metiers)
    total = len(metiers)
    metiers = metiers[:MAX_METIERS]
    st.caption(f"Les {len(metiers)} métiers les plus compatibles sur {total}. "
               + (MESSAGE_ORDRE_METIERS if joue else MESSAGE_SANS_REPONSE))
    st.session_state["pourcentages_metiers"] = {m["id_metier"]: m["pourcentage"] for m in metiers}

    for m in metiers:
        with carte_style(f"metier_{m['id_metier']}", survol=True):
            texte, pct, bouton = st.columns([6, 1.3, 1.6], vertical_alignment="center")
            with texte:
                _titre_carte(m["metier"])
                elements = [("Touche aussi ce domaine", "neutre")] if m.get("secondaire") else []
                if m.get("duree") and m["duree"] != DUREE_NON_RENSEIGNEE:
                    elements.append((m["duree"], "corail"))
                if elements:
                    st.markdown(etiquettes(elements), unsafe_allow_html=True)
                st.write(phrase(m["description"]))
                if m["pourquoi"]:
                    st.caption(f"💡 Pourquoi : {m['pourquoi']}")
                for note in m["notes"]:
                    st.caption(f"⚠️ {note}")
            with pct:
                _badge_pourcentage(m["pourcentage"])
            with bouton:
                if st.button("Voir la fiche →", key=f"fiche_{m['id_metier']}", use_container_width=True):
                    st.session_state["metier_choisi"] = m["id_metier"]
                    aller_a("fiche_metier")
    st.caption(f"% de compatibilité : {ETIQUETTE_COMPATIBILITE}. " + source_metiers()
               + " · Métiers et domaines : fichier de l'équipe (HYPOTHÈSE).")


# --- Fiche métier ------------------------------------------------------------------------------

def paragraphe_presentation(metier) -> str:
    """Paragraphe de présentation : description du fichier métiers (sinon le quotidien), recopiée."""
    for col in (M_DESCRIPTION, M_QUOTIDIEN):
        texte = str(metier.get(col) or "").strip()
        if texte:
            return texte
    return "Information non disponible."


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
    pct = st.session_state.get("pourcentages_metiers", {}).get(metier["id_metier"])
    if pct is not None:
        st.markdown(f'<span class="etiquette etiquette-violet">{pct} % compatible · HYPOTHÈSE</span>',
                    unsafe_allow_html=True)

    with carte_style("presentation_metier"):
        st.subheader("Présentation")
        st.write(paragraphe_presentation(metier))
        lien = metier["lien_onisep"]
        st.caption(SOURCE_METIERS + (f" · [Lire la fiche complète]({lien})" if lien else ""))
    _pourquoi(metier["raisons"], metier["notes"])

    st.subheader("Les détails")
    for col, chiffre in zip(st.columns(3), chiffres_metier(metier)):
        with col, carte_style(f"chiffre_{chiffre['titre']}"):
            st.metric(chiffre["titre"], chiffre["valeur"])
            st.caption(chiffre["source"])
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
               + (MESSAGE_ORDRE if joue else MESSAGE_SANS_REPONSE.replace(
                   "Ordre alphabétique", "Ordre alphabétique des formations")))
    if not lieu_ok:
        st.info(MESSAGE_LIEU + " (bloc « Où veux-tu étudier ? » ci-dessus).")

    def carte(f):
        _titre_carte(f["formation"])
        st.markdown(_etiquettes_formation(f), unsafe_allow_html=True)
        if lieu_ok and f["proximite"]:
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
    if not lieu.bloc_complet(st.session_state):
        st.title(libelle or "Formation")
        st.info(MESSAGE_LIEU + ".")
        if bloc_lieu():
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

    lignes, masques = filtrer_etablissements(ajouter_distances(lignes, reponses), reponses)
    total = len(lignes)
    lignes = lignes[:MAX_ETABLISSEMENTS]
    st.subheader(f"Où la suivre : les {len(lignes)} établissements les plus proches"
                 if total > len(lignes) else f"Où la suivre ({total} établissement{'s' if total > 1 else ''})")
    st.caption("Les plus proches d'abord (distance à vol d'oiseau depuis ta commune)."
               + (f" {total} au total, on montre les {MAX_ETABLISSEMENTS} plus proches." if total > len(lignes) else ""))
    if masques:
        st.caption(f"📍 {masques} établissement{'s' if masques > 1 else ''} plus loin masqué"
                   f"{'s' if masques > 1 else ''} (trajet ou région que tu as indiqués). "
                   "Change tes réponses dans « Où veux-tu étudier ? » pour les voir.")
    tableau = [{
        "Établissement": ou_a_completer(l["etablissement"]),
        "Ville": ou_a_completer(l["ville"]),
        "Distance": texte_distance(l.get("distance_km")),
        "Département": ou_a_completer(l["departement"]),
        "Taux d'accès (%)": ou_a_completer(l["taux_acces"]),
        "Apprentissage": ou_a_completer(l["apprentissage"]),
        "Fiche Parcoursup": l["lien_parcoursup"] or None,
    } for l in lignes]
    st.dataframe(tableau, hide_index=True, use_container_width=True, column_config={
        "Fiche Parcoursup": st.column_config.LinkColumn("Fiche Parcoursup", display_text="Ouvrir"),
    })
    st.caption("Distance : HYPOTHÈSE (centre de ta commune = moyenne des formations Parcoursup de la commune, "
               "sinon du département ; jamais ton adresse). " + SOURCE_FORMATIONS)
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
        "Distance": texte_distance(e.get("distance_km")),
        "Fiche Parcoursup": e["lien_parcoursup"] or None,
    } for e in equivalentes], hide_index=True, use_container_width=True, column_config={
        "Fiche Parcoursup": st.column_config.LinkColumn("Fiche Parcoursup", display_text="Ouvrir"),
    })
