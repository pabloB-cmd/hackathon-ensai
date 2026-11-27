"""Formations Parcoursup proches des réponses de l'élève — propriétaire : Charles (à valider par Pablo).

Méthode (HYPOTHÈSE de l'équipe, pas un verdict) :
1. centres d'intérêt : chaque réponse touche des centres (reponses_vers_centres.csv) ; une formation
   gagne, pour chacun de ses centres (liens_centre_parcoursup.csv), le nombre de réponses qui le touchent ;
2. métier cité (ambition_metiers) : bonus aux formations qui mènent à ce métier
   (colonne formations_parcoursup de metiers_onisep.csv) ;
3. proximité et contraintes : règles de regles_questionnaires.csv sur les infos de formations.csv
   (département, internat, public/privé, apprentissage…). Ces règles n'excluent jamais :
   bonus, ou simple information / point de vigilance. À score égal : même département, puis même région.

Données : formations.csv (RÉEL, Parcoursup 2025, MESR, + infos carte Parcoursup 2026) ;
liens et métiers (Onisep). Les rapprochements Onisep <-> Parcoursup sont automatiques, à vérifier.
"""

import re
from collections import defaultdict
from functools import lru_cache
from pathlib import Path

import pandas as pd

from engine.metiers import (
    DOSSIER_DATA,
    FICHIERS_METIERS,
    INFO_NON_DISPONIBLE,
    _en_liste,
    _lire,
    centres_touches,
    charger_donnees,
    fichiers_manquants,
    normaliser_choix,
    regles_actives,
)

# Fichiers sans lesquels le classement des formations est impossible
# (regles_questionnaires.csv est facultatif : sans lui, aucune règle n'est appliquée).
FICHIERS_FORMATIONS = FICHIERS_METIERS + ["formations.csv", "liens_centre_parcoursup.csv"]


def message_formations() -> str | None:
    """Message à afficher par la page si le classement est impossible, sinon None."""
    return INFO_NON_DISPONIBLE if fichiers_manquants(FICHIERS_FORMATIONS) else None

BONUS_METIER_CITE = 3  # HYPOTHÈSE de l'équipe : un métier cité pèse comme 3 réponses
SANS_IDEE = {"pas encore d'idee", "je ne sais pas", "aucune idee"}
SOURCE_FORMATIONS = ("Parcoursup 2025 (MESR) ; infos établissement : MESR, carte Parcoursup 2026 ; "
                     "liens métiers et centres d'intérêt : Onisep")
COLONNES_FORMATIONS = ["cod_aff_form", "LIB_FOR_VOE_INS", "G_EA_LIB_VX", "ville_etab", "dep_lib",
                       "region_etab_aff", "Fili", "Taux_acces_ens", "capa_fin", "lien_parcoursup",
                       "domaines", "double_cursus",
                       # infos établissement, fusionnées dans formations.csv (ex-formations_infos.csv)
                       "statut_etablissement", "apprentissage", "internat",
                       "partiellement_a_distance", "amenagement_sportif", "cout_indicatif"]
# Les règles qui citaient l'ancien fichier visent désormais formations.csv.
FICHIERS_REGLES_FORMATIONS = {"formations.csv", "formations_infos.csv"}


@lru_cache(maxsize=None)
def charger_formations(dossier: Path = DOSSIER_DATA) -> dict:
    formations = _lire("formations.csv", dossier)[COLONNES_FORMATIONS]
    formations = formations.set_index("cod_aff_form", drop=False)

    liens = _lire("liens_centre_parcoursup.csv", dossier)
    liens["nb_metiers_communs"] = pd.to_numeric(liens["nb_metiers_communs"], errors="coerce").fillna(1)
    centres_de = defaultdict(list)  # cod_aff_form -> [(id_centre, force)]
    for c, cod, force in zip(liens.id_centre, liens.cod_aff_form_parcoursup, liens.nb_metiers_communs):
        centres_de[cod].append((c, force))

    tous_metiers = _lire("metiers_onisep.csv", dossier)
    metiers = tous_metiers[["id_metier", "metier"]].copy()
    metiers["base"] = metiers["metier"].map(base_metier)
    # formations_parcoursup : cod_aff_form séparés par « ; » (ex-liens_metier_parcoursup.csv)
    vers_parcoursup = {m: {c for c in s.split(";") if c.strip()}
                       for m, s in zip(tous_metiers.id_metier, tous_metiers.formations_parcoursup)}

    region_du_dep = (formations[formations.dep_lib != ""].groupby("dep_lib")["region_etab_aff"]
                     .agg(lambda s: s.mode().iat[0]).to_dict())
    return {"formations": formations, "centres_de": dict(centres_de), "metiers": metiers,
            "metier_vers_formations": vers_parcoursup,
            "region_du_dep": {normaliser_choix(d): r for d, r in region_du_dep.items()}}


def base_metier(nom: str) -> str:
    """« illustrateur/trice » -> « illustrateur » ; « chef/fe comptable » -> « chef comptable »."""
    return normaliser_choix(re.sub(r"/\w+", "", nom))


def metiers_cites(texte, donnees: dict | None = None) -> list[tuple[str, str, str]]:
    """Métiers Onisep reconnus dans le texte libre : [(fragment cité, id_metier, nom du métier)]."""
    if donnees is None:
        if fichiers_manquants(FICHIERS_FORMATIONS):
            return []  # la page affiche INFO_NON_DISPONIBLE (voir message_formations)
        donnees = charger_formations()
    trouves = []
    for fragment in re.split(r"[,;\n]|\bou\b|\bet\b", normaliser_choix(" ".join(_en_liste(texte)))):
        fragment = fragment.strip(" .")
        if len(fragment) < 4 or fragment in SANS_IDEE:
            continue
        motif = re.compile(rf"(?<!\w){re.escape(fragment)}(?!\w)")
        for id_m, nom, base in donnees["metiers"].itertuples(index=False):
            # \w{0,3} : tolère une terminaison au féminin (« infirmière » pour « infirmier »)
            if motif.search(base) or re.search(rf"(?<!\w){re.escape(base)}\w{{0,3}}(?!\w)", fragment):
                trouves.append((fragment, id_m, nom))
    return trouves


def _condition_vraie(condition: str, valeur: str, departement_eleve: str) -> bool | None:
    """Évalue une condition de regles_questionnaires.csv ; None si non gérée ici."""
    cond = condition.strip()
    if cond == "égal à département de l'élève":
        return bool(departement_eleve) and normaliser_choix(valeur) == departement_eleve
    if cond.startswith("égal à "):
        return normaliser_choix(valeur) == normaliser_choix(cond[len("égal à "):])
    return None  # « distance la plus courte », « valeur élevée » : pas de donnée sur l'élève


def formations_proches(reponses, domaine: str | None = None, n: int = 10,
                       donnees: dict | None = None) -> list[dict]:
    """Les n formations Parcoursup les plus proches des réponses (st.session_state ou dict)."""
    if donnees is None:
        if fichiers_manquants(FICHIERS_FORMATIONS):
            return []  # la page affiche INFO_NON_DISPONIBLE (voir message_formations)
        donnees = charger_formations()
    formations = donnees["formations"]
    touches = centres_touches(reponses, charger_donnees())

    score = defaultdict(float)
    force = defaultdict(float)
    raisons = defaultdict(list)
    libelles = charger_donnees()["libelles"]
    for cod, centres in donnees["centres_de"].items():
        for id_centre, f in centres:
            if id_centre in touches:
                score[cod] += len(touches[id_centre])
                force[cod] += f
                for r in dict.fromkeys(touches[id_centre]):
                    raisons[cod].append(f"{r} → {libelles.get(id_centre, id_centre)}")

    for fragment, id_m, nom in metiers_cites(reponses.get("ambition_metiers"), donnees):
        for cod in donnees["metier_vers_formations"].get(id_m, ()):
            score[cod] += BONUS_METIER_CITE
            raisons[cod].append(f"tu as cité « {fragment} » → mène au métier {nom}")

    candidats = [c for c in score if c in formations.index]
    if domaine:
        candidats = [c for c in candidats if domaine in formations.at[c, "domaines"].split(";")]
    if not candidats:
        return []

    dep_eleve = normaliser_choix((_en_liste(reponses.get("geo_departement")) or [""])[0])
    region_eleve = donnees["region_du_dep"].get(dep_eleve, "")
    notes = defaultdict(list)
    regles = regles_actives(reponses)
    regles = regles[regles["fichier"].isin(FICHIERS_REGLES_FORMATIONS)]
    sous = formations.loc[candidats]
    for r in regles.itertuples():
        colonne = "dep_lib" if r.colonne == "departement" else r.colonne
        if colonne not in sous.columns:
            continue
        for cod, valeur in sous[colonne].items():
            if not _condition_vraie(r.condition, valeur, dep_eleve):
                continue
            texte = f"tu as dit « {r.reponse} » → {r.explication_affichee}"
            if r.effet in ("bonus", "filtre souple"):
                score[cod] += float(r.poids or 0)
                raisons[cod].append(texte)
            else:  # vigilance, info : jamais de malus ni d'exclusion
                notes[cod].append(f"{'À vérifier' if r.effet == 'vigilance' else 'Info'} : {r.explication_affichee}")

    def proximite(cod):
        if dep_eleve and normaliser_choix(formations.at[cod, "dep_lib"]) == dep_eleve:
            return 0
        if region_eleve and formations.at[cod, "region_etab_aff"] == region_eleve:
            return 1
        return 2

    candidats.sort(key=lambda c: (-score[c], proximite(c), -force[c], formations.at[c, "LIB_FOR_VOE_INS"]))
    resultats = []
    for cod in candidats[:n]:
        f = formations.loc[cod]
        resultats.append({
            "cod_aff_form": cod,
            "formation": f["LIB_FOR_VOE_INS"],
            "etablissement": f["G_EA_LIB_VX"],
            "ville": f["ville_etab"],
            "departement": f["dep_lib"],
            "type": f["Fili"],
            "taux_acces": f["Taux_acces_ens"],
            "lien_parcoursup": f["lien_parcoursup"],
            "statut": f["statut_etablissement"] or "information non disponible",
            "apprentissage": f["apprentissage"] or "information non disponible",
            "internat": f["internat"] or "information non disponible",
            "double_cursus": f["double_cursus"],
            "domaines": f["domaines"],
            "raisons": list(dict.fromkeys(raisons[cod])),
            "notes": list(dict.fromkeys(notes[cod])),
            "score": score[cod],
            "proximite": ["ton département", "ta région", "ailleurs"][proximite(cod)],
            "source": SOURCE_FORMATIONS,
        })
    return resultats
