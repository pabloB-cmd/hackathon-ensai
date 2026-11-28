"""Métiers proches des réponses de l'élève — propriétaire : Charles (fichier à valider par Pablo).

Données (dans data/, voir docs/DONNEES.md) :
- metiers.csv : fiches métiers (fichier de l'équipe, HYPOTHÈSE ; noms de colonnes dans engine/colonnes.py) ;
- liens_questionnaire_metiers.csv : réponse -> métiers (liens : HYPOTHÈSE de l'équipe).
Centres d'intérêt, durée et conditions de travail de metiers.csv sont DÉDUITS par
scripts/enrichir_metiers.py (HYPOTHÈSE) ; le texte libre (nom, description) fonctionne aussi.

Méthode (HYPOTHÈSE, pas un verdict) : le score d'un métier est la somme des `poids` des liens vérifiés.
- type_lien = centre_interet : `cible` fait partie des centres d'intérêt du métier ;
- type_lien = colonne_metier : `condition` appliquée à la colonne `cible` du métier ;
- texte libre (ambition_metiers, interets_sujets) : un mot du texte est dans le nom (ou la description).
Les liens de poids 0 ne comptent pas dans le score : ils ajoutent une note ([vigilance], [info])
ou portent le filtre de durée (ambition_duree : durée d'accès ≤ choix, durées vides gardées).
Les liens de poids négatif (matieres_difficiles, ajout Pablo) baissent le score et ajoutent une note.
"""

import re
import unicodedata
from collections import defaultdict
from functools import lru_cache
from pathlib import Path

import pandas as pd

from engine.colonnes import (
    FICHIER_METIERS, M_CENTRES, M_DESCRIPTION, M_DIFFICILES, M_DOMAINE, M_DOMAINES_SECONDAIRES, M_DUREE,
    M_FORMATIONS, M_ID, M_LIEN, M_MARCHE, M_NOM, M_PREVISION, M_QUOTIDIEN, M_RECRUTEMENT, M_SALAIRE,
    M_SOURCE, M_TYPES_FORMATIONS, SEP_CENTRES, SEP_TYPES, en_liste,
)
from engine.types_formations import formations_des_types

RACINE = Path(__file__).resolve().parent.parent
DOSSIER_DATA = RACINE / "data"

INFO_NON_DISPONIBLE = "information non disponible"
DUREE_NON_RENSEIGNEE = "durée non renseignée"
CLE_DUREE = "ambition_duree"
CLES_TEXTE = {"ambition_metiers": 4, "interets_sujets": 5, "interets_progres": 5}  # clé -> longueur min. des mots (HYPOTHÈSE)
MOTS_VIDES = {"dans", "avec", "pour", "sans", "sous", "chez", "plus", "tout", "tous", "toute", "toutes",
              "faire", "etre", "avoir", "aime", "aimer", "veux", "voudrais", "metier", "metiers", "travail",
              "travailler", "encore", "idee", "peut", "comme", "aussi", "entre", "leur", "leurs", "cette",
              "quelque", "chose", "choses", "beaucoup", "autre", "autres"}
FICHIERS_METIERS = ["liens_questionnaire_metiers.csv", FICHIER_METIERS]
# Colonnes de metiers.csv lues par le code ; absente → vide (affichée « Information à compléter »).
COLONNES_METIERS = [M_ID, M_NOM, M_DOMAINE, M_DOMAINES_SECONDAIRES, M_TYPES_FORMATIONS, M_SALAIRE,
                    M_DESCRIPTION, M_MARCHE, M_PREVISION, M_CENTRES, M_FORMATIONS, M_QUOTIDIEN, M_LIEN,
                    M_DUREE, M_SOURCE, M_RECRUTEMENT, M_DIFFICILES]


def normaliser_choix(texte) -> str:
    """Forme de comparaison tolérante d'un choix de questionnaire.

    Minuscules, sans accents, apostrophe typographique -> ', espaces autour de « / » supprimés,
    terminaisons inclusives retirées (« Curieux·se » -> « curieux », « Seul·e » -> « seul »).
    À appliquer des deux côtés (réponse de l'élève et valeur des CSV).
    """
    t = str(texte).replace("’", "'").lower()
    t = re.sub(r"·[^\s,()/]*", "", t)
    t = "".join(c for c in unicodedata.normalize("NFKD", t) if not unicodedata.combining(c))
    t = re.sub(r"\s*/\s*", "/", t)
    return re.sub(r"\s+", " ", t).strip()


# Durée d'études (années), clés normalisées ; « plus » = au-delà de bac + 5.
DUREES = {normaliser_choix(k): v for k, v in
          {"0": 0, "0 (bac)": 0, "0 (CAP)": 0, "2 ans": 2, "3 ans": 3, "5 ans": 5, "plus": 99}.items()}


def fichiers_manquants(noms, dossier: Path = DOSSIER_DATA) -> list[str]:
    """Noms des fichiers absents de data/ (liste vide si tout est là)."""
    return [nom for nom in noms if not (Path(dossier) / nom).exists()]


def message_metiers() -> str | None:
    """Message à afficher par la page si le classement est impossible, sinon None."""
    return INFO_NON_DISPONIBLE if fichiers_manquants(FICHIERS_METIERS) else None


def _lire(nom: str, dossier: Path) -> pd.DataFrame:
    return pd.read_csv(dossier / nom, dtype=str, keep_default_na=False, encoding="utf-8")


def normaliser_code(valeur) -> str:
    """Code cod_aff_form en texte : sans espaces ni « .0 » final (ex. « 2519.0 » → « 2519 »)."""
    code = str(valeur).strip()
    return code[:-2] if code.endswith(".0") else code


def _en_liste(valeur) -> list[str]:
    """Accepte None, une chaîne ou une liste ; renvoie une liste de chaînes non vides."""
    if valeur is None:
        return []
    if isinstance(valeur, str):
        valeur = [valeur]
    return [str(v).strip() for v in valeur if str(v).strip()]


def mots(texte) -> set[str]:
    """Mots normalisés d'un texte (lettres et chiffres)."""
    return set(re.findall(r"[a-z0-9]+", normaliser_choix(texte)))


def mots_du_texte(texte, longueur_min: int = 4) -> set[str]:
    """Mots utiles d'un texte libre : assez longs, hors mots courants."""
    return {m for m in mots(" ".join(_en_liste(texte))) if len(m) >= longueur_min and m not in MOTS_VIDES}


TERMINAISONS = ("trices", "teurs", "trice", "teur", "euses", "euse", "eurs", "eur", "ieres", "iere",
                 "iers", "ier", "iennes", "ienne", "iens", "ien", "ennes", "enne", "es", "e", "s")


def racine(mot: str) -> str:
    """Retire une terminaison masculine/féminine courante (« illustratrice », « illustrateur » -> « illustra »)."""
    for t in TERMINAISONS:
        if mot.endswith(t) and len(mot) - len(t) >= 4:
            return mot[: -len(t)]
    return mot


def mot_present(mot: str, vocabulaire: set[str]) -> bool:
    """Mot présent, en tolérant le féminin et le pluriel (« illustratrice » ~ « illustrateur »)."""
    r = racine(mot)
    return mot in vocabulaire or any(len(v) >= 4 and racine(v) == r for v in vocabulaire)


def preparer_donnees(liens: pd.DataFrame, metiers: pd.DataFrame) -> dict:
    """Prépare les liens et les métiers (utilisé aussi par les tests avec de petits tableaux)."""
    liens = liens.copy()
    liens["reponse_norm"] = liens["reponse"].map(normaliser_choix)
    liens["poids"] = pd.to_numeric(liens["poids"], errors="coerce").fillna(0.0)
    metiers = metiers.copy()
    for col in COLONNES_METIERS:
        if col not in metiers.columns:
            metiers[col] = ""
    metiers[COLONNES_METIERS] = metiers[COLONNES_METIERS].fillna("").astype(str)
    metiers = metiers.set_index(M_ID, drop=False)
    metiers["_centres"] = metiers[M_CENTRES].map(
        lambda s: {normaliser_choix(c) for c in s.split(SEP_CENTRES) if c.strip()})
    metiers["_secondaires"] = metiers[M_DOMAINES_SECONDAIRES].map(
        lambda s: {x.strip() for x in re.split(r"[|;,]", s) if x.strip()})
    metiers["_mots_nom"] = metiers[M_NOM].map(mots)
    metiers["_mots_desc"] = (metiers[M_NOM] + " " + metiers[M_DESCRIPTION]).map(mots)
    return {"liens": liens, "metiers": metiers}


@lru_cache(maxsize=None)
def charger_donnees(dossier: Path = DOSSIER_DATA) -> dict:
    """Lit les 2 fichiers une seule fois."""
    return preparer_donnees(_lire("liens_questionnaire_metiers.csv", dossier),
                            _lire(FICHIER_METIERS, dossier))


def duree_max(reponses) -> int | None:
    """Durée max choisie par l'élève, ou None (pas de réponse, « Je ne sais pas »)."""
    choix = [DUREES[n] for n in map(normaliser_choix, _en_liste(reponses.get(CLE_DUREE, [])))
             if n in DUREES]
    return max(choix) if choix else None


def lignes_actives(reponses, liens: pd.DataFrame) -> list:
    """Lignes de liens déclenchées par les réponses (texte libre : dès qu'un texte est saisi)."""
    actives = []
    for ligne in liens.itertuples():
        if ligne.cle_question in CLES_TEXTE:
            if mots_du_texte(reponses.get(ligne.cle_question), CLES_TEXTE[ligne.cle_question]):
                actives.append(ligne)
        elif ligne.reponse_norm in {normaliser_choix(v) for v in _en_liste(reponses.get(ligne.cle_question))}:
            actives.append(ligne)
    return actives


def condition_vraie(condition: str, valeur: str) -> bool:
    """Conditions de type colonne_metier : égal à X, non vide, contient X, commence par « A » ou égal à « B »."""
    cond, v = condition.strip(), normaliser_choix(valeur)
    if cond == "non vide":
        return bool(v)
    if cond.startswith("égal à "):
        return v == normaliser_choix(cond[len("égal à "):])
    if cond.startswith("contient "):
        return normaliser_choix(cond[len("contient "):]) in {x.strip() for x in v.split(";")}
    if cond.startswith("commence par"):
        debut, *egal = [normaliser_choix(x) for x in re.findall(r"«\s*(.*?)\s*»", cond)]
        return v.startswith(debut) or v in egal
    return False


def _type_note(explication: str) -> tuple[str, str]:
    """« [vigilance] texte » -> (« À vérifier », « texte »)."""
    m = re.match(r"\[(\w+)\]\s*(.*)", explication)
    if not m:
        return "Info", explication
    return ("À vérifier" if m.group(1) == "vigilance" else m.group(1).capitalize()), m.group(2)


def metiers_proches(reponses, domaine: str | None = None, n: int = 10,
                    donnees: dict | None = None) -> list[dict]:
    """Les n métiers les plus proches des réponses (st.session_state ou dict).

    domaine : id de domaine (ex. « sante ») comparé au domaine principal (domainId) ; None = pas de filtre.
    Filtre ambition_duree : durée d'accès ≤ choix ; les métiers à durée vide sont gardés.
    """
    if donnees is None:
        if fichiers_manquants(FICHIERS_METIERS):
            return []  # la page affiche INFO_NON_DISPONIBLE (voir message_metiers)
        donnees = charger_donnees()
    metiers = donnees["metiers"]
    score, raisons, notes = _scores_metiers(reponses, donnees)

    limite = duree_max(reponses)
    resultats = []
    for i, s in score.items():
        m = metiers.loc[i]
        if domaine and m[M_DOMAINE] != domaine:
            continue
        duree = m[M_DUREE].strip()
        if limite is not None and duree and DUREES.get(normaliser_choix(duree), 99) > limite:
            continue
        resultats.append(_resultat_metier(i, m, s, raisons[i], notes[i]))
    resultats.sort(key=lambda r: (-r["score"], -len(r["raisons"]), r["metier"]))
    return resultats[:n]


def _scores_metiers(reponses, donnees: dict) -> tuple[dict, dict, dict]:
    """(score, raisons, notes) par id_metier, à partir des liens déclenchés par les réponses."""
    metiers = donnees["metiers"]
    score, raisons, notes = defaultdict(float), defaultdict(list), defaultdict(list)
    for ligne in lignes_actives(reponses, donnees["liens"]):
        if ligne.cible == CLE_DUREE:
            continue  # filtre de durée, appliqué plus bas
        if ligne.type_lien == "centre_interet":
            cible = normaliser_choix(ligne.cible)
            ids = [i for i, centres in metiers["_centres"].items() if cible in centres]
        elif ligne.cle_question in CLES_TEXTE:
            colonne = "_mots_desc" if "description" in ligne.cible else "_mots_nom"
            utiles = mots_du_texte(reponses.get(ligne.cle_question), CLES_TEXTE[ligne.cle_question])
            ids = [i for i, voc in metiers[colonne].items() if any(mot_present(m, voc) for m in utiles)]
        elif ligne.cible in metiers.columns:
            ids = [i for i, v in metiers[ligne.cible].items() if condition_vraie(ligne.condition, v)]
        else:
            ids = []
        for i in ids:
            if ligne.poids > 0:
                score[i] += ligne.poids
                raisons[i].append(ligne.explication_affichee)
            elif ligne.poids < 0:  # malus (ex. matieres_difficiles) : baisse le score + note affichée
                score[i] += ligne.poids
                notes[i].append("{} : {}".format(*_type_note(ligne.explication_affichee)))
            else:
                notes[i].append("{} : {}".format(*_type_note(ligne.explication_affichee)))
    return score, raisons, notes


# Colonnes de metiers.csv recopiées telles quelles pour la fiche métier, sous leur nom de colonne
# (vide si absente : affichée « Information à compléter »).
COLONNES_FICHE = [M_SALAIRE, M_MARCHE, M_PREVISION, M_RECRUTEMENT, M_DIFFICILES]


def _resultat_metier(i, m, score, raisons, notes) -> dict:
    duree = str(m.get(M_DUREE, "")).strip()
    resultat = {
        "id_metier": i,
        "metier": m[M_NOM],
        "description": m.get(M_DESCRIPTION, ""),
        "quotidien": m.get(M_QUOTIDIEN, ""),
        "lien_onisep": m.get(M_LIEN, ""),
        "duree": duree or DUREE_NON_RENSEIGNEE,
        "domaine_principal": m.get(M_DOMAINE, ""),
        "domaines_secondaires": sorted(m.get("_secondaires", set())),
        "formations_parcoursup": [normaliser_code(c) for c in str(m.get(M_FORMATIONS, "")).split(";")
                                  if c.strip()],
        "types_formations": en_liste(m.get(M_TYPES_FORMATIONS, ""), SEP_TYPES),
        "raisons": list(dict.fromkeys(raisons)),
        "notes": list(dict.fromkeys(notes)),
        "score": score,
        "source": m.get(M_SOURCE, ""),
    }
    resultat.update({col: str(m.get(col, "")).strip() for col in COLONNES_FICHE})
    return resultat


# --- Écrans « Métiers du domaine » et « Fiche métier » (ajouts Pablo, validés avec Charles) ------
# Différence avec metiers_proches : TOUS les métiers du domaine sont gardés ; les réponses ne font
# que les réordonner (HYPOTHÈSE de l'équipe). Sans réponse : ordre alphabétique.

NOTE_DUREE = "À vérifier : durée d'études plus longue que ton choix"


def _trop_long(duree: str, limite: int | None) -> bool:
    return limite is not None and bool(duree) and DUREES.get(normaliser_choix(duree), 99) > limite


def metiers_du_domaine(reponses, domaine: str, donnees: dict | None = None) -> list[dict]:
    """Tous les métiers du domaine (principal, puis secondaire), réordonnés par les réponses.

    Tri : domaine principal d'abord, puis score décroissant, nombre de raisons, nom. Les métiers plus
    longs que la durée choisie (ambition_duree) ne sont pas retirés : ils passent en fin de liste avec une note.
    """
    if donnees is None:
        if fichiers_manquants(FICHIERS_METIERS):
            return []
        donnees = charger_donnees()
    metiers = donnees["metiers"]
    score, raisons, notes = _scores_metiers(reponses, donnees)
    limite = duree_max(reponses)
    resultats = []
    dans_domaine = (metiers[M_DOMAINE] == domaine) | metiers["_secondaires"].map(lambda s: domaine in s)
    for i, m in metiers[dans_domaine].iterrows():
        r = _resultat_metier(i, m, score.get(i, 0.0), raisons.get(i, []), notes.get(i, []))
        r["secondaire"] = m[M_DOMAINE] != domaine
        r["trop_long"] = _trop_long(str(m.get(M_DUREE, "")).strip(), limite)
        if r["trop_long"]:
            r["notes"].append(NOTE_DUREE)
        resultats.append(r)
    resultats.sort(key=lambda r: (r["secondaire"], r["trop_long"], -r["score"], -len(r["raisons"]),
                                  normaliser_choix(r["metier"])))
    return resultats


def fiche_metier(id_metier: str, reponses=None, donnees: dict | None = None) -> dict | None:
    """Un métier avec ses raisons et notes (None si l'id est inconnu ou les fichiers absents)."""
    if donnees is None:
        if fichiers_manquants(FICHIERS_METIERS):
            return None
        donnees = charger_donnees()
    metiers = donnees["metiers"]
    if id_metier not in metiers.index:
        return None
    score, raisons, notes = _scores_metiers(reponses or {}, donnees)
    m = metiers.loc[id_metier]
    return _resultat_metier(id_metier, m, score.get(id_metier, 0.0),
                            raisons.get(id_metier, []), notes.get(id_metier, []))


# --- Formations d'un métier, triées par liens_questionnaire_formations.csv (HYPOTHÈSE de l'équipe) --
# Aucune formation n'est exclue : les règles ajoutent un bonus et une raison, ou une note.

FICHIERS_FORMATIONS_METIER = ["liens_questionnaire_formations.csv", "formations.csv"]
REGLES_IGNOREES = {"(reponses des interets, qualites, motivations)", "ambition_metiers"}  # clés normalisées
REPONSE_DEPARTEMENT = "(departement)"
EFFETS_SCORE = {"bonus", "filtre souple", "tri", "filtre"}
PROXIMITES = ["ton département", "ta région", "ailleurs"]
A_COMPLETER = "Information à compléter"
COLONNES_ETABLISSEMENT = {
    "cod_aff_form": "cod_aff_form", "formation": "LIB_FOR_VOE_INS", "etablissement": "G_EA_LIB_VX",
    "ville": "ville_etab", "departement": "dep_lib", "region": "region_etab_aff", "type": "Fili",
    "taux_acces": "Taux_acces_ens", "capacite": "capa_fin", "lien_parcoursup": "lien_parcoursup",
    "statut": "statut_etablissement", "apprentissage": "apprentissage", "internat": "internat",
}


def preparer_formations(liens: pd.DataFrame, formations: pd.DataFrame) -> dict:
    """Prépare les règles et les formations (utilisé aussi par les tests avec de petits tableaux)."""
    liens = liens.copy()
    liens = liens[~liens["cle_question"].map(normaliser_choix).isin(REGLES_IGNOREES)]
    liens["reponse_norm"] = liens["reponse"].map(normaliser_choix)
    liens["poids"] = pd.to_numeric(liens["poids"], errors="coerce").fillna(0.0)
    formations = formations.copy()
    for col in COLONNES_ETABLISSEMENT.values():
        if col not in formations.columns:
            formations[col] = ""
    formations["cod_aff_form"] = formations["cod_aff_form"].map(normaliser_code)
    formations = formations.set_index("cod_aff_form", drop=False)
    avec_dep = formations[formations["dep_lib"].str.strip() != ""]
    region_du_dep = {normaliser_choix(d): g["region_etab_aff"].mode().iat[0]
                     for d, g in avec_dep.groupby("dep_lib")}
    return {"liens": liens, "formations": formations, "region_du_dep": region_du_dep}


@lru_cache(maxsize=None)
def charger_formations_metier(dossier: Path = DOSSIER_DATA) -> dict:
    return preparer_formations(_lire("liens_questionnaire_formations.csv", dossier),
                               _lire("formations.csv", dossier))


def _nombre(valeur) -> float | None:
    try:
        return float(str(valeur).replace(",", ".").strip())
    except ValueError:
        return None


def condition_formation(condition: str, valeur: str, dep: str, region: str) -> bool:
    """Conditions de liens_questionnaire_formations.csv ; dep et region sont ceux de l'élève."""
    cond, v = condition.strip(), normaliser_choix(valeur)
    if cond in ("égal à la réponse", "égal à geo_departement"):
        return bool(dep) and v == dep
    if cond == "égal à la région de geo_departement":
        return bool(region) and v == normaliser_choix(region)
    if cond.startswith("égal à "):
        return v == normaliser_choix(cond[len("égal à "):])
    if cond.startswith("différent de "):
        return bool(v) and v != normaliser_choix(cond[len("différent de "):])
    if cond.startswith("dans "):
        return v in {normaliser_choix(x) for x in cond[len("dans "):].split(";")}
    m = re.match(r"([≥≤])\s*([\d.,]+)", cond)
    if m:
        x, seuil = _nombre(valeur), float(m.group(2).replace(",", "."))
        if x is None:
            return False
        return x >= seuil if m.group(1) == "≥" else x <= seuil
    return False


def _regles_actives_formations(reponses, liens: pd.DataFrame) -> list[tuple]:
    """[(règle, réponse affichée)] déclenchées par les réponses."""
    actives = []
    dep = (_en_liste(reponses.get("geo_departement")) or [""])[0]
    for r in liens.itertuples():
        if r.reponse_norm == REPONSE_DEPARTEMENT:
            if dep:
                actives.append((r, dep))
            continue
        choix = {normaliser_choix(v): v for v in _en_liste(reponses.get(r.cle_question))}
        if r.reponse_norm in choix:
            actives.append((r, choix[r.reponse_norm]))
    return actives


def _texte_regle(explication: str, ligne) -> str:
    """Remplace {colonne} par la valeur de la formation (vide → Information à compléter)."""
    return re.sub(r"\{(\w+)\}", lambda m: str(ligne.get(m.group(1), "")).strip() or A_COMPLETER, explication)


def _contexte(reponses, donnees: dict) -> tuple[list, str, str]:
    dep = normaliser_choix((_en_liste(reponses.get("geo_departement")) or [""])[0])
    region = donnees["region_du_dep"].get(dep, "")
    return _regles_actives_formations(reponses, donnees["liens"]), dep, region


def evaluer_formation(ligne, actives, dep: str, region: str) -> dict:
    """Score, raisons (« Pourquoi on te propose ça ») et notes d'une ligne de formations.csv."""
    # Pas de cumul : les règles sur la même colonne et la même condition (ex. trajet court, logement
    # « Non », mobilité proche → même département) ne comptent qu'une fois, avec le poids le plus fort.
    meilleures, notes = {}, []
    for r, rep in actives:
        if r.colonne not in ligne.index or not condition_formation(r.condition, ligne[r.colonne], dep, region):
            continue
        texte = _texte_regle(r.explication_affichee, ligne)
        if r.effet in EFFETS_SCORE:
            cle = (r.colonne, r.condition)
            if cle not in meilleures or r.poids > meilleures[cle][0]:
                meilleures[cle] = (r.poids, f"{texte} (tu as répondu « {rep} »)")
        else:
            notes.append(f"{'À vérifier' if r.effet == 'vigilance' else 'Info'} : {texte}")
    score = sum(p for p, _ in meilleures.values())
    raisons = [t for _, t in meilleures.values()]
    if dep and normaliser_choix(ligne["dep_lib"]) == dep:
        proximite = 0
    elif region and ligne["region_etab_aff"] == region:
        proximite = 1
    else:
        proximite = 2
    return {"score": score, "raisons": list(dict.fromkeys(raisons)), "notes": list(dict.fromkeys(notes)),
            "rang_proximite": proximite, "proximite": PROXIMITES[proximite] if dep else ""}


def _ligne_etablissement(ligne, evaluation: dict) -> dict:
    resultat = {cle: str(ligne[col]).strip() for cle, col in COLONNES_ETABLISSEMENT.items()}
    resultat.update(evaluation)
    return resultat


def _cle_tri(r: dict) -> tuple:
    return -r["score"], r["rang_proximite"], normaliser_choix(r.get("formation", "")), \
        normaliser_choix(r.get("etablissement", ""))


def formations_du_metier(id_metier: str, reponses=None, donnees_metiers: dict | None = None,
                         donnees_formations: dict | None = None) -> list[dict]:
    """Formations Parcoursup qui mènent au métier, regroupées par intitulé (LIB_FOR_VOE_INS).

    Une carte = un intitulé ; son score, ses raisons et sa proximité sont ceux de son meilleur
    établissement. Tri : score décroissant, puis proximité (département, région), puis nom.
    """
    reponses = reponses or {}
    if donnees_formations is None:
        if fichiers_manquants(FICHIERS_FORMATIONS_METIER):
            return []
        donnees_formations = charger_formations_metier()
    metier = fiche_metier(id_metier, {}, donnees_metiers)
    if metier is None:
        return []
    formations = donnees_formations["formations"]
    # Codes Parcoursup du métier ; à défaut, formations de ses types (data/types_formations.csv, HYPOTHÈSE).
    codes = metier["formations_parcoursup"] or formations_des_types(metier["types_formations"])
    cods = [c for c in codes if c in formations.index]
    actives, dep, region = _contexte(reponses, donnees_formations)
    meilleures, nombres = {}, {}
    for cod in cods:
        ligne = formations.loc[cod]
        r = _ligne_etablissement(ligne, evaluer_formation(ligne, actives, dep, region))
        libelle = r["formation"] or A_COMPLETER
        nombres[libelle] = nombres.get(libelle, 0) + 1
        if libelle not in meilleures or _cle_tri(r) < _cle_tri(meilleures[libelle]):
            meilleures[libelle] = r
    cartes = []
    for libelle, r in meilleures.items():
        cartes.append({**r, "formation": libelle, "nb_etablissements_metier": nombres[libelle]})
    return sorted(cartes, key=_cle_tri)


def etablissements(libelle: str, reponses=None, donnees_formations: dict | None = None) -> list[dict]:
    """Tous les établissements de formations.csv qui proposent cet intitulé, triés par les réponses."""
    if donnees_formations is None:
        if fichiers_manquants(FICHIERS_FORMATIONS_METIER):
            return []
        donnees_formations = charger_formations_metier()
    formations = donnees_formations["formations"]
    actives, dep, region = _contexte(reponses or {}, donnees_formations)
    lignes = [_ligne_etablissement(ligne, evaluer_formation(ligne, actives, dep, region))
              for _, ligne in formations[formations["LIB_FOR_VOE_INS"] == libelle].iterrows()]
    return sorted(lignes, key=_cle_tri)


def metiers_cites(texte, donnees: dict | None = None) -> list[tuple[str, str, str]]:
    """Métiers dont le nom contient un mot du texte libre : [(mot, id_metier, nom du métier)]."""
    if donnees is None:
        if fichiers_manquants(FICHIERS_METIERS):
            return []
        donnees = charger_donnees()
    trouves = []
    for mot in sorted(mots_du_texte(texte, CLES_TEXTE["ambition_metiers"])):
        for i, voc in donnees["metiers"]["_mots_nom"].items():
            if mot_present(mot, voc):
                trouves.append((mot, i, donnees["metiers"].at[i, M_NOM]))
    return trouves


def source_metiers(donnees: dict | None = None) -> str:
    """Source à afficher sous la liste, lue dans la colonne `source` du fichier métiers (absente → non disponible)."""
    if donnees is None:
        if fichiers_manquants([FICHIER_METIERS]):
            return f"Source : {INFO_NON_DISPONIBLE}"
        donnees = {"metiers": _lire(FICHIER_METIERS, DOSSIER_DATA)}
    if M_SOURCE not in donnees["metiers"].columns:
        return f"Source : {INFO_NON_DISPONIBLE}"
    sources = sorted(s for s in donnees["metiers"][M_SOURCE].unique() if s)
    return "Source : " + " ; ".join(sources) if sources else f"Source : {INFO_NON_DISPONIBLE}"


# --- Compatibilité : interface utilisée par engine/formations_proches.py (version de Pablo, main).
# Ces fonctions lisent les anciennes tables (reponses_vers_centres.csv, regles_questionnaires.csv) ;
# si elles sont absentes, elles renvoient un résultat vide et l'étape correspondante est sautée.

CLES_REPONSES = ["interets_matieres_aimees", "interets_matieres_reussies", "interets_loisirs",
                 "interets_activites", "ambition_moteur", "perso_qualites"]
FORMULES = {
    "interets_matieres_aimees": "tu aimes",
    "interets_matieres_reussies": "tu réussis en",
    "interets_loisirs": "tu aimes",
    "interets_activites": "tu pratiques",
    "ambition_moteur": "ce qui te motive",
    "perso_qualites": "tu es",
}
COLONNES_REGLES = ["cle_question", "reponse", "fichier", "colonne", "condition", "effet", "poids",
                   "explication_affichee", "statut"]


def centres_touches(reponses, donnees: dict) -> dict[str, list[str]]:
    """id_centre -> raisons « tu aimes : Dessin » ; donnees["vers_centres"] : (clé, réponse normalisée) -> [id]."""
    touches = defaultdict(list)
    for cle in CLES_REPONSES:
        for rep in _en_liste(reponses.get(cle, [])):
            for id_centre in donnees.get("vers_centres", {}).get((cle, normaliser_choix(rep)), []):
                touches[id_centre].append(f"{FORMULES[cle]} : {rep}")
    return dict(touches)


def regles_actives(reponses, regles: pd.DataFrame | None = None) -> pd.DataFrame:
    """Règles de regles_questionnaires.csv déclenchées par les réponses ; tableau vide si le fichier manque."""
    if regles is None:
        if fichiers_manquants(["regles_questionnaires.csv"]):
            return pd.DataFrame(columns=COLONNES_REGLES)
        regles = _lire("regles_questionnaires.csv", DOSSIER_DATA)
    garde = [normaliser_choix(v) in {normaliser_choix(x) for x in _en_liste(reponses.get(cle))}
             for cle, v in zip(regles["cle_question"], regles["reponse"])]
    return regles[garde]
