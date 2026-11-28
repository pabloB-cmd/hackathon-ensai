"""Établissements les plus proches — propriétaire : Charles.

Mise à jour : point de départ = centre de la VILLE choisie (moyenne GPS de ses formations, HYPOTHÈSE),
sinon centre du département. Filtre de distance 5 / 25 / 50 / 100 / 200 km / sans limite, prérempli selon
le domicile, le logement et le trajet (HYPOTHÈSE). « Bibliothèque universitaire » : les données ne le disent
pas, on considère les formations universitaires (licence, L.AS, PASS, BUT) comme « avec BU » (HYPOTHÈSE).

On ne demande que le département (jamais d'adresse ni de code postal : la base officielle des codes
postaux de La Poste n'a pas de coordonnées GPS). Point de départ = centre du département = moyenne des
coordonnées GPS des formations de ce département dans data/formations.csv (HYPOTHÈSE de l'équipe).
Distance à vol d'oiseau (km) jusqu'aux coordonnées GPS de la formation (RÉEL, Parcoursup 2025).
Trajet maximum → distance maximum : HYPOTHÈSE de l'équipe (25 km / 60 km / pas de limite).
"""

import math
import re
from functools import lru_cache

import pandas as pd

from engine.profil import RACINE
from engine.questionnaires.geographie import TRAJETS

CHEMIN_FORMATIONS = RACINE / "data" / "formations.csv"
DISTANCE_MAX = {TRAJETS[0]: 25, TRAJETS[1]: 60, TRAJETS[2]: None}  # km, HYPOTHÈSE
NB_ETABLISSEMENTS = 10
NON = "Non"
SANS_LIMITE = "Sans limite"
DISTANCES = {"5 km": 5, "25 km": 25, "50 km": 50, "100 km": 100, "200 km": 200, SANS_LIMITE: None}
VILLE_SEULE = {"Paris"}  # le département suffit
AVEC_BU, SANS_BU_IMPORTE = "Oui", "Peu importe"
BU = {AVEC_BU: True, "Non": False, SANS_BU_IMPORTE: None}
FILIERES_UNIVERSITAIRES = {"Licence", "Licence_Las", "PASS", "BUT"}  # « avec BU » : HYPOTHÈSE
# Distance préremplie (HYPOTHÈSE) : chez les parents → selon le trajet ; quitter le domicile → plus loin.
DISTANCE_TRAJET = {TRAJETS[0]: "25 km", TRAJETS[1]: "50 km", TRAJETS[2]: "100 km"}
DISTANCE_LOGEMENT = {"J'ai les moyens de louer un logement": SANS_LIMITE,
                     "J'ai besoin d'un logement étudiant (CROUS)": "200 km"}


@lru_cache(maxsize=1)
def _formations() -> pd.DataFrame:
    df = pd.read_csv(CHEMIN_FORMATIONS, dtype=str, keep_default_na=False, encoding="utf-8",
                     usecols=["cod_aff_form", "cod_uai", "LIB_FOR_VOE_INS", "dep_lib", "region_etab_aff",
                              "latitude", "longitude", "ville_etab", "Fili", "fil_lib_voe_acc", "G_EA_LIB_VX",
                              "lien_parcoursup", "Taux_acces_ens"])
    df["ville"] = df["ville_etab"].map(ville_sans_arrondissement)
    df["lat"] = pd.to_numeric(df["latitude"], errors="coerce")
    df["lon"] = pd.to_numeric(df["longitude"], errors="coerce")
    return df


def ville_sans_arrondissement(ville: str) -> str:
    """« Lyon 8e  Arrondissement » → « Lyon » (Paris, Lyon, Marseille) ; sinon le nom tel quel."""
    v = re.sub(r"\s+", " ", str(ville or "")).strip()
    m = re.match(r"^(Paris|Lyon|Marseille)(\s|$)", v)
    return m.group(1) if m else v


@lru_cache(maxsize=None)
def villes_du_departement(departement) -> list:
    """Communes du département présentes dans Parcoursup (arrondissements regroupés), triées."""
    if not departement:
        return []
    df = _formations()
    return sorted({v for v in df.loc[df["dep_lib"] == departement, "ville"] if v})


@lru_cache(maxsize=1)
def centres_villes() -> dict:
    """{(département, ville): (lat, lon)} : moyenne des coordonnées GPS de ses formations (HYPOTHÈSE)."""
    df = _formations().dropna(subset=["lat", "lon"])
    moyennes = df.groupby(["dep_lib", "ville"])[["lat", "lon"]].mean()
    return {k: (row.lat, row.lon) for k, row in moyennes.iterrows()}


def distance_preremplie(reponses: dict) -> str:
    """Choix du filtre de distance prérempli selon le domicile, le logement et le trajet (HYPOTHÈSE)."""
    if reponses.get("geo_domicile") == "Quitter le domicile familial":
        return DISTANCE_LOGEMENT.get(reponses.get("geo_logement"), "200 km")
    return DISTANCE_TRAJET.get(reponses.get("geo_temps_trajet_max"), SANS_LIMITE)


@lru_cache(maxsize=1)
def centres_departements() -> dict:
    """{département: (lat, lon)} : moyenne des coordonnées GPS de ses formations (HYPOTHÈSE)."""
    df = _formations().dropna(subset=["lat", "lon"])
    moyennes = df.groupby("dep_lib")[["lat", "lon"]].mean()
    return {dep: (row.lat, row.lon) for dep, row in moyennes.iterrows() if dep.strip()}


@lru_cache(maxsize=1)
def _coordonnees() -> dict:
    df = _formations().dropna(subset=["lat", "lon"])
    return {c: (la, lo) for c, la, lo in zip(df["cod_aff_form"], df["lat"], df["lon"])}


@lru_cache(maxsize=1)
def nb_etablissements_par_formation() -> dict:
    """{intitulé: nombre d'établissements différents (cod_uai)} dans formations.csv (RÉEL, Parcoursup 2025)."""
    df = _formations()
    return df[df["cod_uai"] != ""].groupby("LIB_FOR_VOE_INS")["cod_uai"].nunique().to_dict()


def distance_km(a, b) -> float:
    """Distance à vol d'oiseau (formule de haversine), en km."""
    (la1, lo1), (la2, lo2) = a, b
    p1, p2 = math.radians(la1), math.radians(la2)
    dp, dl = p2 - p1, math.radians(lo2 - lo1)
    h = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * 6371 * math.asin(math.sqrt(h))


def etablissements_proches(lignes: list[dict], reponses: dict, n: int = NB_ETABLISSEMENTS) -> tuple[list, int]:
    """(au plus n établissements, les plus proches d'abord, avec « distance_km » ; nombre écartés par les filtres).

    Filtre de distance STRICT (Charles) : seulement les établissements à une distance ≤ au rayon choisi
    (distance exacte, avant arrondi) ; aucun dans le rayon → liste vide. Sans coordonnées GPS : écarté dès
    qu'un rayon est choisi. Même région si « autre région » = Non. Bibliothèque universitaire : appliquée
    seulement s'il reste au moins un établissement.
    """
    dep = reponses.get("geo_departement") or ""
    depart = centres_villes().get((dep, reponses.get("geo_ville"))) or centres_departements().get(dep)
    coords = _coordonnees()
    filis = dict(zip(_formations()["cod_aff_form"], _formations()["Fili"]))
    avec = []
    for l in lignes:
        point = coords.get(l.get("cod_aff_form"))
        d = distance_km(depart, point) if depart and point else None
        avec.append({**l, "distance_exacte": d, "distance_km": round(d) if d is not None else None})
    avec.sort(key=lambda l: (l["distance_exacte"] is None, l["distance_exacte"] or 0, l.get("etablissement", "")))
    choix = reponses.get("geo_distance_max")
    limite = DISTANCES[choix] if choix in DISTANCES else DISTANCE_MAX.get(reponses.get("geo_temps_trajet_max"))
    veut_bu = BU.get(reponses.get("geo_bu"))
    region = next((l.get("region") for l in avec if l.get("departement") == reponses.get("geo_departement")), None)
    if region is None:
        df = _formations()
        r = df.loc[df["dep_lib"] == reponses.get("geo_departement"), "region_etab_aff"]
        region = r.iloc[0] if len(r) else None

    def garde(l):
        if limite is not None and (l["distance_exacte"] is None or l["distance_exacte"] > limite):
            return False
        if reponses.get("geo_autre_region") == NON and region and l.get("region") != region:
            return False
        return True

    gardes = [l for l in avec if garde(l)]
    avec_bu = [l for l in gardes if filis.get(l.get("cod_aff_form")) in FILIERES_UNIVERSITAIRES]
    if veut_bu and avec_bu:
        gardes = avec_bu
    return gardes[:n], len(avec) - len(gardes)


def rayon_km(reponses: dict):
    """Rayon choisi en km (None = sans limite)."""
    choix = reponses.get("geo_distance_max")
    return DISTANCES[choix] if choix in DISTANCES else DISTANCE_MAX.get(reponses.get("geo_temps_trajet_max"))


def equivalentes_proches(libelle: str, reponses: dict, n: int = NB_ETABLISSEMENTS) -> list[dict]:
    """Formations équivalentes (même type Parcoursup et même filière, autre intitulé) DANS le rayon choisi.

    Une ligne par intitulé (son établissement le plus proche), les plus proches d'abord. Équivalence : HYPOTHÈSE.
    """
    df = _formations()
    meme = df[df["LIB_FOR_VOE_INS"] == libelle]
    if meme.empty:
        return []
    filis, filieres = set(meme["Fili"]), set(meme["fil_lib_voe_acc"]) - {""}
    candidats = df[df["Fili"].isin(filis) & df["fil_lib_voe_acc"].isin(filieres) & (df["LIB_FOR_VOE_INS"] != libelle)]
    lignes = [{"cod_aff_form": c, "formation": f, "etablissement": e, "ville": v, "departement": d, "region": r,
               "taux_acces": t, "lien_parcoursup": lien}
              for c, f, e, v, d, r, t, lien in zip(candidats["cod_aff_form"], candidats["LIB_FOR_VOE_INS"],
                                                   candidats["G_EA_LIB_VX"], candidats["ville_etab"],
                                                   candidats["dep_lib"], candidats["region_etab_aff"],
                                                   candidats["Taux_acces_ens"], candidats["lien_parcoursup"])]
    proches, _ = etablissements_proches(lignes, {**reponses, "geo_bu": None}, n=len(lignes) or 1)
    meilleures = {}
    for l in proches:
        meilleures.setdefault(l["formation"], l)
    return list(meilleures.values())[:n]
