"""Établissements les plus proches — propriétaire : Charles.

On ne demande que le département (jamais d'adresse ni de code postal : la base officielle des codes
postaux de La Poste n'a pas de coordonnées GPS). Point de départ = centre du département = moyenne des
coordonnées GPS des formations de ce département dans data/formations.csv (HYPOTHÈSE de l'équipe).
Distance à vol d'oiseau (km) jusqu'aux coordonnées GPS de la formation (RÉEL, Parcoursup 2025).
Trajet maximum → distance maximum : HYPOTHÈSE de l'équipe (25 km / 60 km / pas de limite).
"""

import math
from functools import lru_cache

import pandas as pd

from engine.profil import RACINE
from engine.questionnaires.geographie import TRAJETS

CHEMIN_FORMATIONS = RACINE / "data" / "formations.csv"
DISTANCE_MAX = {TRAJETS[0]: 25, TRAJETS[1]: 60, TRAJETS[2]: None}  # km, HYPOTHÈSE
NB_ETABLISSEMENTS = 10
NON = "Non"


@lru_cache(maxsize=1)
def _formations() -> pd.DataFrame:
    df = pd.read_csv(CHEMIN_FORMATIONS, dtype=str, keep_default_na=False, encoding="utf-8",
                     usecols=["cod_aff_form", "cod_uai", "LIB_FOR_VOE_INS", "dep_lib", "region_etab_aff",
                              "latitude", "longitude"])
    df["lat"] = pd.to_numeric(df["latitude"], errors="coerce")
    df["lon"] = pd.to_numeric(df["longitude"], errors="coerce")
    return df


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

    Filtres : distance maximum selon le trajet, et même région si « autre région » = Non. Si aucun
    établissement ne passe les filtres, on ne cache rien : les n plus proches sont gardés (0 écarté).
    Sans coordonnées GPS : distance inconnue (None), en fin de liste.
    """
    depart = centres_departements().get(reponses.get("geo_departement") or "")
    coords = _coordonnees()
    avec = []
    for l in lignes:
        point = coords.get(l.get("cod_aff_form"))
        d = round(distance_km(depart, point)) if depart and point else None
        avec.append({**l, "distance_km": d})
    avec.sort(key=lambda l: (l["distance_km"] is None, l["distance_km"] or 0, l.get("etablissement", "")))
    limite = DISTANCE_MAX.get(reponses.get("geo_temps_trajet_max"))
    region = next((l.get("region") for l in avec if l.get("departement") == reponses.get("geo_departement")), None)
    if region is None:
        df = _formations()
        r = df.loc[df["dep_lib"] == reponses.get("geo_departement"), "region_etab_aff"]
        region = r.iloc[0] if len(r) else None

    def garde(l):
        if limite is not None and (l["distance_km"] is None or l["distance_km"] > limite):
            return False
        if reponses.get("geo_autre_region") == NON and region and l.get("region") != region:
            return False
        return True

    gardes = [l for l in avec if garde(l)]
    if not gardes:
        return avec[:n], 0
    return gardes[:n], len(avec) - len(gardes)
