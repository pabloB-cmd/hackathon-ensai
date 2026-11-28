"""Écrans Métiers du domaine → Fiche métier → Formation — propriétaire : Pablo (refonte visuelle : Charles).

Classement : engine/metiers.py (fonctions de Charles + ajouts). Mise en forme : engine/parcours.py.
Les réponses au QCM général et au bloc « Lieu » ne font que réordonner (HYPOTHÈSE, pas un verdict).
Fiche métier : 10 formations au plus (une ligne par intitulé, avec son nombre d'établissements).
Établissements : seulement si le département est indiqué dans le bloc « Lieu ».
Modifs Charles : métiers 10 au plus avec % de compatibilité (engine/compatibilite.py) ; formations : les 10
qui ont le plus d'établissements ; page formation : bloc « 📍 Trouver les écoles près de chez moi »
(app/lieu.py), 10 établissements au plus, les plus proches d'abord (engine/localisation.py).
"""

import html

import streamlit as st

from app.navigation import aller_a
from app.lieu import MESSAGE_REMPLIR, TITRE_BLOC, lieu_complet
from engine.fiches_formations import RUBRIQUES, fiche_type
from app.qcm import MESSAGE_LIEU
from engine.compatibilite import pourcentages
from engine.redaction import pourquoi_ca_plairait, presentation_courte, salaires
from engine.localisation import (
    DISTANCES, NB_ETABLISSEMENTS, distance_preremplie, equivalentes_proches, etablissements_proches,
    nb_etablissements_par_formation, rayon_km,
)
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
    nom_type_formation, ou_a_completer, phrase, phrases, taux_acces,
)
from engine.precisions import CLE_DETAIL, formations_suivies
from engine.profil import OUI, calculer_scores, charger_cartes, charger_domaines
from engine.questionnaires import reponses_depuis
from engine.questionnaires.lieu import formations_equivalentes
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
    nb = f.get("nb_etablissements", f.get("nb_etablissements_metier", 1))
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
    st.title(f"Métiers : {domaine['nom']}")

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
    # Compatibilité relative au meilleur métier du domaine (HYPOTHÈSE) ; 10 métiers au plus (Charles).
    pct = pourcentages({m["id_metier"]: m["score"] for m in metiers})
    metiers = sorted(metiers, key=lambda m: -pct.get(m["id_metier"], 0))
    cle = f"nb_metiers_{id_domaine}"  # clé de Pablo (effacée par « Recommencer »)
    nb = st.session_state.setdefault(cle, PAR_PAGE_METIERS)
    st.caption((MESSAGE_ORDRE_METIERS if joue else MESSAGE_SANS_QCM)
               + " Compatibilité : 100 % = le métier le plus proche de tes réponses dans ce domaine (HYPOTHÈSE).")

    # Une grande carte horizontale par métier (Charles) : nom, compatibilité, une phrase, « + » à droite.
    for m in metiers[:nb]:
        compat = (f"Compatibilité {pct[m['id_metier']]} %" if m["id_metier"] in pct
                  else "Compatibilité : information non disponible")
        une_phrase = (phrases(m["description"], 1) or [A_COMPLETER])[0]
        with carte_style(f"metier_{m['id_metier']}", survol=True):
            texte, plus = st.columns([8, 1], vertical_alignment="center")
            texte.markdown(f'<p class="titre-carte">{html.escape(str(m["metier"]))}</p>'
                           f'<p class="compat-metier">{html.escape(compat)}</p>'
                           f'<p class="phrase-metier">{html.escape(une_phrase)}</p>', unsafe_allow_html=True)
            if plus.button("+", key=f"fiche_{m['id_metier']}", help="Voir la fiche du métier",
                           use_container_width=True):
                st.session_state["metier_choisi"] = m["id_metier"]
                aller_a("fiche_metier")
    if nb < len(metiers) and st.button(f"Voir les autres métiers (+{len(metiers) - nb})", key=f"plus_{cle}"):
        st.session_state[cle] = len(metiers)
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
    # Fiche réorganisée (Charles) : présentation, pourquoi ça pourrait te plaire, salaire, formations ;
    # une seule note de sources en bas. Recrutements, marché du travail et types de formation retirés.
    st.subheader("Présentation du métier")
    st.write(presentation_courte(metier.get("description")) or A_COMPLETER)

    st.subheader("Pourquoi ça pourrait te plaire")
    domaines = _domaines()
    suivies = formations_suivies(st.session_state.get(CLE_DETAIL),
                                 st.session_state.get("profil", {}).get("objectif"))
    classe = classer([metier], reponses, _scores_swipe(), dict(zip(domaines["id"], domaines["codes_riasec"])),
                     _rangs_salaires(), suivies=suivies)
    texte = pourquoi_ca_plairait(classe[0]["raisons"] if classe else metier["raisons"])
    st.write(texte or "Tes réponses ne disent encore rien de précis sur ce métier : regarde sa présentation "
                      "et ses formations pour te faire une idée.")

    st.subheader("Salaire")
    lignes_salaire = salaires(metier["id_metier"], metier.get("salaire"))
    if lignes_salaire:
        for col, (titre, valeur, estimation) in zip(st.columns(len(lignes_salaire)), lignes_salaire):
            with col, carte_style(f"chiffre_{titre}"):
                st.metric(titre + (" (estimation)" if estimation else ""), valeur)
    else:
        st.write(A_COMPLETER)

    st.subheader("Les formations pour y arriver")
    lien = metier["lien_onisep"]
    note = (f"Sources : présentation, salaire et métiers : fichier de l'équipe (HYPOTHÈSE"
            f"{', estimations à vérifier par Axel' if any(e for _, _, e in lignes_salaire) else ''})"
            f"{f' · [fiche complète]({lien})' if lien else ''} · « Pourquoi » : méthode de l'équipe (HYPOTHÈSE) · "
            f"{ETIQUETTE_LIEN} · formations : {SOURCE_FORMATIONS}")
    formations = formations_du_metier(metier["id_metier"], reponses)
    if not formations:
        st.info("Formations Parcoursup précises (établissements) : information non disponible "
                "(ex. CAP et bac pro, qui ne passent pas par Parcoursup).")
        st.caption(note)
        return
    # Les 10 formations les plus courantes : celles qui ont le plus d'établissements en France (Charles).
    nb_etab = nb_etablissements_par_formation()
    total = len(formations)
    formations = sorted(({**f, "nb_etablissements": nb_etab.get(f["formation"], 1)} for f in formations),
                        key=lambda f: (-f["nb_etablissements"], f["formation"]))[:MAX_FORMATIONS]
    debut = (f"Les {len(formations)} formations les plus courantes sur {total}" if total > len(formations)
             else f"{total} formation{'s' if total > 1 else ''}")
    st.caption(debut + " (celles qui ont le plus d'établissements en France), sans doublon.")

    def carte(f):
        _titre_carte(f["formation"])
        st.markdown(_etiquettes_formation(f), unsafe_allow_html=True)
        if st.button("Voir la formation →", key=f"formation_{f['cod_aff_form']}", use_container_width=True):
            st.session_state["formation_choisie"] = f["formation"]
            aller_a("etablissements")

    _grille(formations, carte, lambda f: f"formation_{f['cod_aff_form']}")
    st.caption(note)  # une seule petite note de sources en bas de la fiche


# --- Formation : liste des établissements -------------------------------------------------------

def ecran_formation():
    libelle = st.session_state.get("formation_choisie")
    if st.button("← Fiche métier"):
        aller_a("fiche_metier")
    reponses = _reponses()
    lignes = etablissements(libelle, reponses) if libelle else []
    if not lignes:
        st.title("Formation")
        st.info(f"Choisis d'abord une formation dans une fiche métier. Établissements : {A_COMPLETER}.")
        return
    st.title(libelle)
    types = sorted({l["type"] for l in lignes if l["type"]})
    duree, etiquette_duree = duree_filiere(types[0]) if len(types) == 1 else (A_COMPLETER, "")
    for col, (titre, valeur) in zip(st.columns(2), [
        ("Type", ", ".join(nom_filiere(t) for t in types) or A_COMPLETER),
        ("Durée", duree),
    ]):
        with col, carte_style(f"chiffre_{titre}"):
            st.metric(titre, valeur)

    # Présentation rédigée comme un court article, PAR TYPE de formation (data/fiches_formations.csv,
    # HYPOTHÈSE à vérifier par Axel) : intertitres sobres, paragraphes, sans cadres (Charles).
    fiche = fiche_type(types[0]) if len(types) == 1 else None
    st.subheader("La formation en bref")
    acces = taux_acces(lignes)
    for cle, intertitre in RUBRIQUES:
        texte = (fiche or {}).get(cle) or ""
        if cle == "rythme" and texte:
            texte = f"Rythme {fiche.get('niveau_rythme') or 'non renseigné'}. {texte}"
        if cle == "entrer":
            if acces == A_COMPLETER:
                debut = "Taux d'accès Parcoursup 2025 : information non disponible. "
            elif acces.startswith("de "):
                debut = f"Le taux d'accès Parcoursup 2025 de cette formation va {acces} selon l'établissement. "
            else:
                debut = f"Le taux d'accès Parcoursup 2025 est de {acces}. "
            texte = debut + texte
        if not texte:
            continue
        st.markdown(f'<p class="intertitre-formation">{html.escape(intertitre, quote=False)}</p>', unsafe_allow_html=True)
        st.markdown(f'<p class="texte-formation">{html.escape(texte, quote=False)}</p>', unsafe_allow_html=True)
    if not fiche:
        st.write("Description détaillée de ce type de formation : information non disponible.")
    st.caption(f"Sources : type, durée et taux d'accès : RÉEL, Parcoursup 2025 ({etiquette_duree or 'durée : information non disponible'}) · "
               f"textes : description générale du type de formation, pas propre à un établissement "
               f"({(fiche or {}).get('etiquette') or 'HYPOTHÈSE'}).")

    # Établissements seulement si « Trouver une école près de chez moi » est rempli (app/lieu.py).
    st.subheader("Établissements")
    if not lieu_complet(st.session_state):
        st.info(MESSAGE_REMPLIR)
        if st.button(TITRE_BLOC, key="aller_lieu", type="primary"):
            aller_a("lieu")
        return
    # Filtre de distance, prérempli selon le domicile, le logement et le trajet (HYPOTHÈSE, Charles).
    if st.session_state.get("geo_distance_max") not in DISTANCES:
        st.session_state["geo_distance_max"] = distance_preremplie(st.session_state)
    if st.session_state.get("w_geo_distance") not in DISTANCES:
        st.session_state["w_geo_distance"] = st.session_state["geo_distance_max"]
    st.session_state["geo_distance_max"] = st.radio("Distance maximum depuis chez toi", list(DISTANCES),
                                                    key="w_geo_distance", horizontal=True)
    # Filtre STRICT (Charles) : seulement les établissements dans le rayon ; titre = nombre réel.
    rayon = rayon_km(st.session_state)
    dans_rayon, _ = etablissements_proches(lignes, st.session_state, n=max(len(lignes), 1))
    lignes = dans_rayon[:NB_ETABLISSEMENTS]
    zone = f"à moins de {rayon} km" if rayon is not None else "sans limite de distance"
    st.caption("Distance à vol d'oiseau depuis le centre de ta ville, sinon de ton département (moyenne des "
               "coordonnées GPS de leurs formations : HYPOTHÈSE de l'équipe) jusqu'à la formation (GPS : RÉEL, "
               "Parcoursup 2025). Bibliothèque universitaire : formations universitaires (HYPOTHÈSE).")
    if not lignes:
        st.warning(f"Aucun établissement {zone}.")
        equivalentes = (equivalentes_proches(libelle, st.session_state)
                        if st.session_state.get("geo_equivalent_ailleurs") != "Non" else [])
        if not equivalentes:
            st.info(f"Rien {zone}. Essaie un rayon plus grand.")
            return
        st.subheader(f"Formations équivalentes {zone} ({len(equivalentes)})")
        st.caption("Ce ne sont PAS la formation choisie : formations du même type et de la même filière "
                   "(Parcoursup 2025, RÉEL ; équivalence : HYPOTHÈSE de l'équipe), dans le même rayon.")
        st.dataframe([{
            "Formation": ou_a_completer(e["formation"]),
            "Établissement": ou_a_completer(e["etablissement"]),
            "Ville": ou_a_completer(e["ville"]),
            "Distance (km)": e["distance_km"],
            "Fiche Parcoursup": e["lien_parcoursup"] or None,
        } for e in equivalentes], hide_index=True, use_container_width=True, column_config={
            "Fiche Parcoursup": st.column_config.LinkColumn("Fiche Parcoursup", display_text="Ouvrir"),
        })
        st.caption(SOURCE_FORMATIONS)
        return
    n = len(dans_rayon)
    titre = f"{n} établissement{'s' if n > 1 else ''} {zone}"
    if n > len(lignes):
        titre += f" : les {len(lignes)} plus proches"
    st.subheader(titre)
    tableau = [{
        "Établissement": ou_a_completer(l["etablissement"]),
        "Ville": ou_a_completer(l["ville"]),
        "Département": ou_a_completer(l["departement"]),
        "Distance (km)": l["distance_km"] if l["distance_km"] is not None else A_COMPLETER,
        "Taux d'accès (%)": ou_a_completer(l["taux_acces"]),
        "Apprentissage": ou_a_completer(l["apprentissage"]),
        "Fiche Parcoursup": l["lien_parcoursup"] or None,
    } for l in lignes]
    st.dataframe(tableau, hide_index=True, use_container_width=True, column_config={
        "Fiche Parcoursup": st.column_config.LinkColumn("Fiche Parcoursup", display_text="Ouvrir"),
    })
    st.caption(SOURCE_FORMATIONS)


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
