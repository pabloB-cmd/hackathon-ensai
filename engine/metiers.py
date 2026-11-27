"""Métiers proches des réponses de l'élève — propriétaire : Charles (fichier à valider par Pablo).

Données (dans data/) :
- metiers_onisep.csv : fiches métiers (RÉEL, source dans la colonne `source`, Onisep MAJ octobre 2026) ;
- liens_metier_centre.csv : centres d'intérêt de chaque métier (Onisep) ;
- centres_interet.csv : libellé de chaque centre (« j'aime dessiner ») ;
- reponses_vers_centres.csv : réponse du questionnaire -> centres (HYPOTHÈSE de l'équipe).

Méthode (HYPOTHÈSE, pas un verdict) : chaque réponse active ses centres ; un centre vaut le
nombre de réponses qui le touchent ; le score d'un métier est la somme des valeurs de ses centres.
"""

import re
import unicodedata
from collections import defaultdict
from functools import lru_cache
from pathlib import Path

import pandas as pd

RACINE = Path(__file__).resolve().parent.parent
DOSSIER_DATA = RACINE / "data"

CLES_REPONSES = [
    "interets_matieres_aimees",
    "interets_matieres_reussies",
    "interets_loisirs",
    "interets_activites",
    "ambition_moteur",
    "perso_qualites",
]
CLE_DUREE = "ambition_duree"

FORMULES = {
    "interets_matieres_aimees": "tu aimes",
    "interets_matieres_reussies": "tu réussis en",
    "interets_loisirs": "tu aimes",
    "interets_activites": "tu pratiques",
    "ambition_moteur": "ce qui te motive",
    "perso_qualites": "tu es",
}

DUREE_NON_RENSEIGNEE = "durée non renseignée"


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


INFO_NON_DISPONIBLE = "information non disponible"
# Fichiers sans lesquels le classement des métiers est impossible.
FICHIERS_METIERS = ["reponses_vers_centres.csv", "liens_metier_centre.csv",
                    "centres_interet.csv", "metiers_onisep.csv"]


def fichiers_manquants(noms, dossier: Path = DOSSIER_DATA) -> list[str]:
    """Noms des fichiers absents de data/ (liste vide si tout est là)."""
    return [nom for nom in noms if not (Path(dossier) / nom).exists()]


def message_metiers() -> str | None:
    """Message à afficher par la page si le classement est impossible, sinon None."""
    return INFO_NON_DISPONIBLE if fichiers_manquants(FICHIERS_METIERS) else None


def _lire(nom: str, dossier: Path) -> pd.DataFrame:
    return pd.read_csv(dossier / nom, dtype=str, keep_default_na=False, encoding="utf-8")


@lru_cache(maxsize=None)
def charger_donnees(dossier: Path = DOSSIER_DATA) -> dict:
    """Lit les 4 fichiers une seule fois et prépare les correspondances."""
    reponses = _lire("reponses_vers_centres.csv", dossier)
    vers_centres = defaultdict(list)  # (cle, reponse) -> [id_centre]
    for r in reponses.itertuples():
        for cle in r.cle_question.split("/"):
            vers_centres[(cle.strip(), normaliser_choix(r.reponse))].append(r.id_centre)

    liens = _lire("liens_metier_centre.csv", dossier)
    centres_du_metier = liens.groupby("id_metier")["id_centre"].apply(list).to_dict()

    centres = _lire("centres_interet.csv", dossier)
    libelles = dict(zip(centres.id_centre, centres.centre_interet))

    metiers = _lire("metiers_onisep.csv", dossier).set_index("id_metier", drop=False)
    return {
        "vers_centres": dict(vers_centres),
        "centres_du_metier": centres_du_metier,
        "libelles": libelles,
        "metiers": metiers,
    }


def _en_liste(valeur) -> list[str]:
    """Accepte None, une chaîne ou une liste ; renvoie une liste de chaînes non vides."""
    if valeur is None:
        return []
    if isinstance(valeur, str):
        valeur = [valeur]
    return [str(v).strip() for v in valeur if str(v).strip()]


def duree_max(reponses) -> int | None:
    """Durée max choisie par l'élève, ou None (pas de réponse, « je ne sais pas »)."""
    choix = [DUREES[n] for n in map(normaliser_choix, _en_liste(reponses.get(CLE_DUREE, [])))
             if n in DUREES]
    return max(choix) if choix else None


def centres_touches(reponses, donnees: dict | None = None) -> dict[str, list[str]]:
    """id_centre -> liste des raisons « tu aimes : dessin » qui le touchent."""
    donnees = donnees or charger_donnees()
    touches = defaultdict(list)
    for cle in CLES_REPONSES:
        for rep in _en_liste(reponses.get(cle, [])):
            for id_centre in donnees["vers_centres"].get((cle, normaliser_choix(rep)), []):
                touches[id_centre].append(f"{FORMULES[cle]} : {rep}")
    return dict(touches)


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
    touches = centres_touches(reponses, donnees)
    if not touches:
        return []
    limite = duree_max(reponses)
    libelles = donnees["libelles"]
    metiers = donnees["metiers"]

    resultats = []
    for id_metier, centres in donnees["centres_du_metier"].items():
        communs = [c for c in dict.fromkeys(centres) if c in touches]
        if not communs or id_metier not in metiers.index:
            continue
        m = metiers.loc[id_metier]
        if domaine and m["domaine_principal"] != domaine:
            continue
        duree = m["ambition_duree"].strip()
        if limite is not None and duree and DUREES.get(normaliser_choix(duree), 99) > limite:
            continue
        raisons = [f"{r} → {libelles.get(c, c)}" for c in communs for r in dict.fromkeys(touches[c])]
        resultats.append({
            "id_metier": id_metier,
            "metier": m["metier"],
            "description": m["description"],
            "quotidien": m["quotidien"],
            "lien_onisep": m["lien_onisep"],
            "duree": duree or DUREE_NON_RENSEIGNEE,
            "domaine_principal": m["domaine_principal"],
            "raisons": raisons,
            "score": sum(len(touches[c]) for c in communs),
            "nb_centres": len(communs),
            "source": m["source"],
        })

    resultats.sort(key=lambda r: (-r["score"], -r["nb_centres"], r["metier"]))
    return resultats[:n]


def source_metiers(donnees: dict | None = None) -> str:
    """Source à afficher sous la liste, lue dans la colonne `source` de metiers_onisep.csv."""
    if donnees is None:
        if fichiers_manquants(["metiers_onisep.csv"]):
            return f"Source : {INFO_NON_DISPONIBLE}"
        donnees = {"metiers": _lire("metiers_onisep.csv", DOSSIER_DATA)}
    sources = sorted(s for s in donnees["metiers"]["source"].unique() if s)
    return "Source : " + " ; ".join(sources) if sources else "Source : information non disponible"


@lru_cache(maxsize=None)
def charger_regles(dossier: Path = DOSSIER_DATA) -> pd.DataFrame:
    """Lit regles_questionnaires.csv (règles HYPOTHÈSE de l'équipe) avec la réponse normalisée."""
    regles = _lire("regles_questionnaires.csv", dossier)
    regles["reponse_norm"] = regles["reponse"].map(normaliser_choix)
    return regles


def regles_actives(reponses, regles: pd.DataFrame | None = None) -> pd.DataFrame:
    """Règles déclenchées par les réponses de l'élève (comparaison tolérante des choix).

    Ne fait qu'identifier les règles : leur effet (bonus, vigilance, info, filtre souple)
    est appliqué par le classement des métiers ou des formations.
    """
    if regles is None:
        if fichiers_manquants(["regles_questionnaires.csv"]):
            return pd.DataFrame(columns=["cle_question", "reponse", "fichier", "colonne", "condition",
                                         "effet", "poids", "explication_affichee", "statut"])
        regles = charger_regles()
    garde = [normaliser_choix(v) in {normaliser_choix(x) for x in _en_liste(reponses.get(cle))}
             for cle, v in zip(regles["cle_question"], regles["reponse"])]
    return regles[garde]
