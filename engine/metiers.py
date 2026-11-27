"""Métiers proches des réponses de l'élève — propriétaire : Charles (fichier à valider par Pablo).

Données (dans data/, voir LISEZMOI_DONNEES.md, « Questionnaire → métiers → formations ») :
- metiers_onisep.csv : fiches métiers (RÉEL, Onisep + France Travail ; source dans la colonne `source`) ;
- liens_questionnaire_metiers.csv : réponse -> métiers (liens : HYPOTHÈSE de l'équipe).

Méthode (HYPOTHÈSE, pas un verdict) : le score d'un métier est la somme des `poids` des liens vérifiés.
- type_lien = centre_interet : `cible` fait partie des centres d'intérêt du métier ;
- type_lien = colonne_metier : `condition` appliquée à la colonne `cible` du métier ;
- texte libre (ambition_metiers, interets_sujets) : un mot du texte est dans le nom (ou la description).
Les liens de poids 0 ne comptent pas dans le score : ils ajoutent une note ([vigilance], [info])
ou portent le filtre de durée (ambition_duree : durée d'accès ≤ choix, durées vides gardées).
"""

import re
import unicodedata
from collections import defaultdict
from functools import lru_cache
from pathlib import Path

import pandas as pd

RACINE = Path(__file__).resolve().parent.parent
DOSSIER_DATA = RACINE / "data"

INFO_NON_DISPONIBLE = "information non disponible"
DUREE_NON_RENSEIGNEE = "durée non renseignée"
CLE_DUREE = "ambition_duree"
CLES_TEXTE = {"ambition_metiers": 4, "interets_sujets": 5}  # clé -> longueur minimale des mots (HYPOTHÈSE)
MOTS_VIDES = {"dans", "avec", "pour", "sans", "sous", "chez", "plus", "tout", "tous", "toute", "toutes",
              "faire", "etre", "avoir", "aime", "aimer", "veux", "voudrais", "metier", "metiers", "travail",
              "travailler", "encore", "idee", "peut", "comme", "aussi", "entre", "leur", "leurs", "cette",
              "quelque", "chose", "choses", "beaucoup", "autre", "autres"}
FICHIERS_METIERS = ["liens_questionnaire_metiers.csv", "metiers_onisep.csv"]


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
    metiers = metiers.set_index("id_metier", drop=False).copy()
    metiers["_centres"] = metiers["centres_interet"].map(
        lambda s: {normaliser_choix(c) for c in s.split("|") if c.strip()})
    metiers["_mots_nom"] = metiers["metier"].map(mots)
    metiers["_mots_desc"] = (metiers["metier"] + " " + metiers.get("description", "")).map(mots)
    return {"liens": liens, "metiers": metiers}


@lru_cache(maxsize=None)
def charger_donnees(dossier: Path = DOSSIER_DATA) -> dict:
    """Lit les 2 fichiers une seule fois."""
    return preparer_donnees(_lire("liens_questionnaire_metiers.csv", dossier),
                            _lire("metiers_onisep.csv", dossier))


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

    domaine : id de domaine (ex. « sante ») comparé à domaine_principal ; None = pas de filtre.
    Filtre ambition_duree : durée d'accès ≤ choix ; les métiers à durée vide sont gardés.
    """
    if donnees is None:
        if fichiers_manquants(FICHIERS_METIERS):
            return []  # la page affiche INFO_NON_DISPONIBLE (voir message_metiers)
        donnees = charger_donnees()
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
            else:
                notes[i].append("{} : {}".format(*_type_note(ligne.explication_affichee)))

    limite = duree_max(reponses)
    resultats = []
    for i, s in score.items():
        m = metiers.loc[i]
        if domaine and m["domaine_principal"] != domaine:
            continue
        duree = m["ambition_duree"].strip()
        if limite is not None and duree and DUREES.get(normaliser_choix(duree), 99) > limite:
            continue
        resultats.append({
            "id_metier": i,
            "metier": m["metier"],
            "description": m["description"],
            "quotidien": m["quotidien"],
            "lien_onisep": m["lien_onisep"],
            "duree": duree or DUREE_NON_RENSEIGNEE,
            "domaine_principal": m["domaine_principal"],
            "formations_parcoursup": [c for c in m.get("formations_parcoursup", "").split(";") if c.strip()],
            "raisons": list(dict.fromkeys(raisons[i])),
            "notes": list(dict.fromkeys(notes[i])),
            "score": s,
            "source": m["source"],
        })
    resultats.sort(key=lambda r: (-r["score"], -len(r["raisons"]), r["metier"]))
    return resultats[:n]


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
                trouves.append((mot, i, donnees["metiers"].at[i, "metier"]))
    return trouves


def source_metiers(donnees: dict | None = None) -> str:
    """Source à afficher sous la liste, lue dans la colonne `source` de metiers_onisep.csv."""
    if donnees is None:
        if fichiers_manquants(["metiers_onisep.csv"]):
            return f"Source : {INFO_NON_DISPONIBLE}"
        donnees = {"metiers": _lire("metiers_onisep.csv", DOSSIER_DATA)}
    sources = sorted(s for s in donnees["metiers"]["source"].unique() if s)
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
