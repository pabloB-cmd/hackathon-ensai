"""Localisation et distances (bloc « Lieu ») — propriétaire : Pablo.

Jamais d'adresse : seulement le code postal et la commune. Logique pure, sans Streamlit.
- Code postal → département : 2 premiers chiffres (3 pour l'outre-mer ; Corse : 200-201 = 2A,
  202-206 = 2B). Numéro → nom du département d'après les codes UAI de data/formations.csv
  (les 3 premiers caractères du code UAI = département ; Parcoursup 2025, RÉEL).
- Communes proposées : celles où Parcoursup 2025 recense au moins une formation (RÉEL).
  Paris, Lyon, Marseille : l'arrondissement est déduit du code postal (75005 → Paris 5e).
- Position de la commune = moyenne des coordonnées GPS des formations de cette commune (HYPOTHÈSE) ;
  commune absente de la liste → moyenne des formations du département (HYPOTHÈSE).
- Distance à vol d'oiseau (formule de haversine), pas un temps de trajet réel.
"""

import math
import re
from functools import lru_cache

import pandas as pd

from engine.profil import RACINE, normaliser

CHEMIN_FORMATIONS = RACINE / "data" / "formations.csv"
HORS_LISTE = "Ma commune n'est pas dans la liste"
ETRANGER = "Etranger"
UAI_SPECIAUX = {"620": "2A", "720": "2B"}  # Corse : préfixes UAI propres
RAYON_TERRE_KM = 6371.0
ETIQUETTE_DISTANCE = ("HYPOTHÈSE : distance à vol d'oiseau depuis le centre de ta commune "
                      "(moyenne des formations Parcoursup 2025 de la commune, sinon du département)")
GRANDES_VILLES = {"75": "Paris", "69": "Lyon", "13": "Marseille"}


def nettoyer_ville(ville: str) -> str:
    """« Paris  5e  Arrondissement » → « Paris 5e Arrondissement » (espaces en trop retirés)."""
    return re.sub(r"\s+", " ", str(ville or "")).strip()


def _nombre(valeur) -> float | None:
    try:
        x = float(str(valeur).replace(",", ".").strip())
    except ValueError:
        return None
    return None if math.isnan(x) else x


def _code(valeur) -> str:
    """Code cod_aff_form en texte, sans « .0 » final (même règle que engine.metiers.normaliser_code)."""
    code = str(valeur).strip()
    return code[:-2] if code.endswith(".0") else code


def _cle_naturelle(texte: str) -> list:
    """Tri « Paris 2e » avant « Paris 10e »."""
    return [int(x) if x.isdigit() else x for x in re.split(r"(\d+)", normaliser(texte))]


@lru_cache(maxsize=1)
def formations_gps() -> pd.DataFrame:
    """cod_aff_form, ville (nettoyée), dep_lib, code_dep, lat, lon (None si absent)."""
    colonnes = ["cod_aff_form", "cod_uai", "ville_etab", "dep_lib", "latitude", "longitude"]
    if not CHEMIN_FORMATIONS.exists():
        return pd.DataFrame(columns=["cod_aff_form", "ville", "dep_lib", "code_dep", "lat", "lon"])
    df = pd.read_csv(CHEMIN_FORMATIONS, dtype=str, usecols=colonnes, keep_default_na=False, encoding="utf-8")
    df = df[df["dep_lib"].str.strip().ne("") & df["dep_lib"].ne(ETRANGER)].copy()
    df["ville"] = df["ville_etab"].map(nettoyer_ville)
    df["code_dep"] = df["cod_uai"].str[:3].map(code_departement_uai)
    df["lat"] = df["latitude"].map(_nombre)
    df["lon"] = df["longitude"].map(_nombre)
    df["cod_aff_form"] = df["cod_aff_form"].map(_code)
    return df[["cod_aff_form", "ville", "dep_lib", "code_dep", "lat", "lon"]]


def code_departement_uai(prefixe: str) -> str:
    """« 035 » → « 35 », « 971 » → « 971 », « 620 » → « 2A »."""
    prefixe = str(prefixe or "")
    if prefixe in UAI_SPECIAUX:
        return UAI_SPECIAUX[prefixe]
    if prefixe.startswith("0") and prefixe[1:].isdigit():
        return prefixe[1:]
    return prefixe


@lru_cache(maxsize=1)
def departements_par_code() -> dict:
    """{« 35 »: « Ille-et-Vilaine »} (nom le plus fréquent pour ce code)."""
    df = formations_gps()
    return {c: g["dep_lib"].mode().iat[0] for c, g in df.groupby("code_dep") if c}


def code_dep_du_code_postal(code_postal: str) -> str | None:
    """Numéro de département d'un code postal à 5 chiffres, ou None si le format est faux."""
    cp = str(code_postal or "").strip()
    if not re.fullmatch(r"\d{5}", cp):
        return None
    if cp.startswith(("97", "98")):
        return cp[:3]
    if cp.startswith("20"):
        return "2A" if cp[:3] in ("200", "201") else "2B"
    return cp[:2]


def departement_du_code_postal(code_postal: str) -> str | None:
    """Nom du département (Parcoursup 2025), ou None (format faux ou département sans formation)."""
    code = code_dep_du_code_postal(code_postal)
    return departements_par_code().get(code) if code else None


def erreur_code_postal(code_postal: str) -> str | None:
    """Message d'erreur à afficher, ou None si le code postal est accepté (vide : pas d'erreur)."""
    cp = str(code_postal or "").strip()
    if not cp:
        return None
    if not re.fullmatch(r"\d{5}", cp):
        return "Un code postal fait 5 chiffres (ex. 35000)."
    if departement_du_code_postal(cp) is None:
        return "Ce code postal ne correspond à aucun département où Parcoursup 2025 recense des formations."
    return None


def communes_du_departement(departement: str) -> list:
    """Communes du département avec au moins une formation (triées), puis « pas dans la liste »."""
    df = formations_gps()
    villes = sorted(set(df.loc[df["dep_lib"] == departement, "ville"]) - {""}, key=_cle_naturelle)
    return villes + [HORS_LISTE] if villes else [HORS_LISTE]


def arrondissement(code_postal: str) -> str | None:
    """Paris, Lyon, Marseille : « Paris 5e Arrondissement » d'après le code postal ; sinon None."""
    cp = str(code_postal or "").strip()
    ville = GRANDES_VILLES.get(cp[:2]) if re.fullmatch(r"\d{5}", cp) else None
    if ville is None or not (cp.startswith(("750", "751", "690", "130"))):
        return None
    numero = int(cp[-2:]) if cp != "75116" else 16
    if numero < 1:
        return None
    return f"{ville} {numero}{'er' if numero == 1 else 'e'} Arrondissement"


def commune_proposee(code_postal: str) -> str | None:
    """Commune à présélectionner : l'arrondissement s'il fait partie de la liste, sinon None."""
    nom = arrondissement(code_postal)
    dep = departement_du_code_postal(code_postal)
    if nom and dep:
        communes = {normaliser(c): c for c in communes_du_departement(dep)}
        return communes.get(normaliser(nom))
    return None


def _centre(lignes: pd.DataFrame) -> tuple | None:
    gps = lignes.dropna(subset=["lat", "lon"])
    return (float(gps["lat"].mean()), float(gps["lon"].mean())) if len(gps) else None


@lru_cache(maxsize=512)
def centre(departement: str, commune: str | None = None) -> tuple | None:
    """(lat, lon) du centre de la commune (HYPOTHÈSE), sinon du département ; None si inconnu.

    Paris, Lyon, Marseille sans arrondissement dans la liste : moyenne de toute la ville.
    """
    df = formations_gps()
    du_dep = df[df["dep_lib"] == departement]
    if commune and commune != HORS_LISTE:
        position = _centre(du_dep[du_dep["ville"] == commune])
        if position:
            return position
        ville = commune.split(" ")[0]
        if ville in GRANDES_VILLES.values():
            position = _centre(du_dep[du_dep["ville"].str.startswith(ville + " ")])
            if position:
                return position
    return _centre(du_dep)


def haversine(a: tuple, b: tuple) -> float:
    """Distance à vol d'oiseau en km entre deux points (lat, lon)."""
    lat1, lon1, lat2, lon2 = map(math.radians, (*a, *b))
    h = math.sin((lat2 - lat1) / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2
    return 2 * RAYON_TERRE_KM * math.asin(math.sqrt(h))


@lru_cache(maxsize=1)
def _positions() -> dict:
    df = formations_gps().dropna(subset=["lat", "lon"])
    return {c: (la, lo) for c, la, lo in zip(df["cod_aff_form"], df["lat"], df["lon"])}


def distance_km(cod_aff_form: str, origine: tuple | None) -> float | None:
    """Distance (km) entre le centre de l'élève et une formation ; None si l'un des deux manque de GPS."""
    if origine is None:
        return None
    position = _positions().get(_code(cod_aff_form))
    return haversine(origine, position) if position else None


def texte_distance(km: float | None) -> str:
    if km is None:
        return "information non disponible"
    return "moins de 1 km" if km < 1 else f"{km:.0f} km"
