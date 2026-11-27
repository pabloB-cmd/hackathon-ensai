"""Formations Parcoursup proches des réponses de l'élève — propriétaire : Charles (à valider par Pablo).

Méthode (data/LISEZMOI_DONNEES.md, « Questionnaire → métiers → formations » ; règles : HYPOTHÈSE) :
1. les 10 métiers les mieux classés (engine/metiers.py) donnent un bonus aux formations qui y mènent
   (colonne formations_parcoursup) et à celles de leur domaine_principal ;
2. métier cité (ambition_metiers) : bonus si le libellé contient un mot du texte ou si la formation
   mène au métier cité ;
3. puis les règles de liens_questionnaire_formations.csv : bonus, note (vigilance, info),
   « filtre souple » (la zone choisie passe d'abord, sans rien exclure), « filtre » (ambition_duree).
   Les réponses Famille ne font jamais disparaître une formation.

Données : formations.csv (RÉEL, Parcoursup 2025, MESR, + infos carte Parcoursup 2026) ;
métiers Onisep. Les rapprochements Onisep <-> Parcoursup sont automatiques, à vérifier.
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
    _type_note,
    charger_donnees,
    fichiers_manquants,
    metiers_cites,
    metiers_proches,
    mot_present,
    mots,
    mots_du_texte,
    normaliser_choix,
)

NB_METIERS_BIEN_CLASSES = 10
CLE_REGLES_METIERS = "(réponses des intérêts, qualités, motivations)"
SOURCE_FORMATIONS = ("Parcoursup 2025 (MESR) ; infos établissement : MESR, carte Parcoursup 2026 ; "
                     "métiers : Onisep")
COLONNES_FORMATIONS = ["cod_aff_form", "LIB_FOR_VOE_INS", "G_EA_LIB_VX", "ville_etab", "dep_lib",
                       "region_etab_aff", "Fili", "Taux_acces_ens", "capa_fin", "pct_bours", "lien_parcoursup",
                       "domaines", "double_cursus", "statut_etablissement", "apprentissage", "internat",
                       "partiellement_a_distance", "amenagement_sportif", "cout_indicatif",
                       "cout_scolarite_onisep"]
FICHIERS_FORMATIONS = FICHIERS_METIERS + ["formations.csv", "liens_questionnaire_formations.csv"]


def message_formations() -> str | None:
    """Message à afficher par la page si le classement est impossible, sinon None."""
    return INFO_NON_DISPONIBLE if fichiers_manquants(FICHIERS_FORMATIONS) else None


def base_metier(nom: str) -> str:
    """« illustrateur/trice » -> « illustrateur » ; « chef/fe comptable » -> « chef comptable »."""
    return normaliser_choix(re.sub(r"/\w+", "", nom))


@lru_cache(maxsize=None)
def charger_formations(dossier: Path = DOSSIER_DATA) -> dict:
    formations = _lire("formations.csv", dossier)[COLONNES_FORMATIONS]
    formations = formations.set_index("cod_aff_form", drop=False)
    regles = _lire("liens_questionnaire_formations.csv", dossier)
    regles["reponse_norm"] = regles["reponse"].map(normaliser_choix)
    regles["poids"] = pd.to_numeric(regles["poids"], errors="coerce").fillna(0.0)
    region_du_dep = (formations[formations.dep_lib != ""].groupby("dep_lib")["region_etab_aff"]
                     .agg(lambda s: s.mode().iat[0]).to_dict())
    return {"formations": formations, "regles": regles,
            "mots_libelle": formations["LIB_FOR_VOE_INS"].map(mots).to_dict(),
            "region_du_dep": {normaliser_choix(d): r for d, r in region_du_dep.items()}}


def _nombre(valeur) -> float | None:
    m = re.search(r"-?\d+(?:[.,]\d+)?", str(valeur))
    return float(m.group().replace(",", ".")) if m else None


def condition_formation(condition: str, valeur: str, dep_eleve: str, region_eleve: str) -> bool | None:
    """Évalue une condition de liens_questionnaire_formations.csv ; None si non gérée."""
    cond, v = condition.strip(), normaliser_choix(valeur)
    if cond in ("égal à geo_departement", "égal à la réponse"):
        return bool(dep_eleve) and v == dep_eleve
    if cond == "égal à la région de geo_departement":
        return bool(region_eleve) and v == normaliser_choix(region_eleve)
    if cond.startswith("égal à "):
        return v == normaliser_choix(cond[len("égal à "):])
    if cond.startswith("différent de "):
        return bool(v) and v != normaliser_choix(cond[len("différent de "):])  # vide = inconnu
    if cond.startswith("dans "):
        return v in {normaliser_choix(x) for x in cond[len("dans "):].split(";")}
    m = re.match(r"([≤≥])\s*(\d+(?:[.,]\d+)?)", cond)
    if m:
        x, seuil = _nombre(valeur), float(m.group(2).replace(",", "."))
        return x is not None and (x <= seuil if m.group(1) == "≤" else x >= seuil)
    return None


def _remplir(explication: str, formation: pd.Series, metiers: list[str] | None = None) -> str:
    """Remplace {metier} et {colonne} dans le texte affiché."""
    def valeur(m):
        cle = m.group(1)
        if cle == "metier":
            return ", ".join(metiers or []) or INFO_NON_DISPONIBLE
        return str(formation.get(cle, "")) or INFO_NON_DISPONIBLE
    return re.sub(r"\{(\w+)\}", valeur, explication)


def formations_proches(reponses, domaine: str | None = None, n: int = 10,
                       donnees: dict | None = None) -> list[dict]:
    """Les n formations Parcoursup les plus proches des réponses (st.session_state ou dict)."""
    if donnees is None:
        if fichiers_manquants(FICHIERS_FORMATIONS):
            return []  # la page affiche INFO_NON_DISPONIBLE (voir message_formations)
        donnees = charger_formations()
    formations, regles = donnees["formations"], donnees["regles"]
    score, raisons, notes = defaultdict(float), defaultdict(list), defaultdict(list)

    def poids_regle(colonne, cle=CLE_REGLES_METIERS):
        r = regles[(regles.cle_question == cle) & (regles.colonne == colonne)]
        return (r.poids.iat[0], r.explication_affichee.iat[0]) if len(r) else (0.0, "")

    # 1. métiers bien classés
    top = metiers_proches(reponses, n=NB_METIERS_BIEN_CLASSES)
    p_form, txt_form = poids_regle("cod_aff_form")
    p_dom, txt_dom = poids_regle("domaines")
    metiers_de = defaultdict(list)
    for m in top:
        for cod in m["formations_parcoursup"]:
            metiers_de[cod].append(m["metier"])
    for cod, noms in metiers_de.items():
        if cod in formations.index:
            score[cod] += p_form
            raisons[cod].append(_remplir(txt_form, formations.loc[cod], noms[:3]))
    domaines_top = {m["domaine_principal"] for m in top if m["domaine_principal"]}
    if domaines_top and p_dom:
        for cod, doms in formations["domaines"].items():
            if domaines_top & set(doms.split(";")):
                score[cod] += p_dom
                raisons[cod].append(txt_dom)

    # 2. métier cité
    texte = reponses.get("ambition_metiers")
    utiles = mots_du_texte(texte, 4)
    if utiles:
        p_cite, txt_cite = poids_regle("LIB_FOR_VOE_INS", "ambition_metiers")
        cites = set()
        for _, id_m, _ in metiers_cites(texte):
            cites |= set(charger_donnees()["metiers"].at[id_m, "formations_parcoursup"].split(";"))
        for cod, voc in donnees["mots_libelle"].items():
            if cod in cites or any(mot_present(m, voc) for m in utiles):
                score[cod] += p_cite
                raisons[cod].append(txt_cite)

    candidats = [c for c in score if c in formations.index]
    if domaine:
        candidats = [c for c in candidats if domaine in formations.at[c, "domaines"].split(";")]
    if not candidats:
        return []

    # 3. règles déclenchées par les réponses
    dep_eleve = normaliser_choix((_en_liste(reponses.get("geo_departement")) or [""])[0])
    region_eleve = donnees["region_du_dep"].get(dep_eleve, "")
    sous = formations.loc[candidats]
    exclues, zone, zone_active = set(), set(), False
    for r in regles.itertuples():
        if r.cle_question == "geo_departement":
            continue  # « tri » : proximité, utilisée pour départager (plus bas)
        if r.cle_question == CLE_REGLES_METIERS or r.cle_question == "ambition_metiers":
            continue  # déjà appliquées (étapes 1 et 2)
        if r.reponse_norm not in {normaliser_choix(v) for v in _en_liste(reponses.get(r.cle_question))}:
            continue
        if r.colonne not in sous.columns:
            continue
        if r.effet == "filtre souple":
            zone_active = True
        for cod, valeur in sous[r.colonne].items():
            ok = condition_formation(r.condition, valeur, dep_eleve, region_eleve)
            if ok is None:
                continue
            if r.effet == "filtre":
                if not ok and not r.cle_question.startswith("famille_"):  # Famille : jamais d'exclusion
                    exclues.add(cod)
            elif not ok:
                continue
            elif r.effet == "bonus":
                score[cod] += r.poids
                raisons[cod].append(_remplir(r.explication_affichee, sous.loc[cod]))
            elif r.effet == "filtre souple":
                zone.add(cod)
                raisons[cod].append(_remplir(r.explication_affichee, sous.loc[cod]))
            elif r.effet in ("vigilance", "info"):
                etiquette, txt = _type_note(f"[{r.effet}] {r.explication_affichee}")
                notes[cod].append(f"{etiquette} : {_remplir(txt, sous.loc[cod])}")

    candidats = [c for c in candidats if c not in exclues]

    def proximite(cod):
        if dep_eleve and normaliser_choix(formations.at[cod, "dep_lib"]) == dep_eleve:
            return 0
        if region_eleve and formations.at[cod, "region_etab_aff"] == region_eleve:
            return 1
        return 2

    candidats.sort(key=lambda c: (0 if (not zone_active or c in zone) else 1, -score[c], proximite(c),
                                  formations.at[c, "LIB_FOR_VOE_INS"]))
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
            "statut": f["statut_etablissement"] or INFO_NON_DISPONIBLE,
            "apprentissage": f["apprentissage"] or INFO_NON_DISPONIBLE,
            "internat": f["internat"] or INFO_NON_DISPONIBLE,
            "double_cursus": f["double_cursus"],
            "domaines": f["domaines"],
            "raisons": list(dict.fromkeys(raisons[cod])),
            "notes": list(dict.fromkeys(notes[cod])),
            "score": score[cod],
            "dans_ta_zone": (cod in zone) if zone_active else None,
            "proximite": ["ton département", "ta région", "ailleurs"][proximite(cod)],
            "source": SOURCE_FORMATIONS,
        })
    return resultats
