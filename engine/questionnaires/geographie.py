"""Départements, régions et trajets — propriétaire : Pablo.

Les questions sont dans engine/questionnaires/lieu.py (bloc « Lieu »).
Jamais d'adresse : seulement le département. Départements et régions tirés de
data/formations.csv (RÉEL, Parcoursup 2025).
"""

from engine.profil import normaliser
from engine.questionnaires.commun import formations_reduites, joindre

TRAJETS = ["Moins de 30 min", "Jusqu'à 1 h", "Plus d'1 h"]
# Anciennes réponses de geo_mobilite (plus demandée), lues par engine/affiner.criteres_filtrage.
PRES, DEPARTEMENT, REGION, FRANCE, ETRANGER = (
    "Près de chez moi", "Mon département", "Ma région", "Partout en France", "À l'étranger")

# Noms lisibles des types de formations Parcoursup (colonne Fili).
NOMS_FILI = {
    "BTS": "BTS", "BUT": "BUT", "Licence": "licences", "Licence_Las": "licences accès santé (LAS)",
    "PASS": "PASS", "CPGE": "prépas (CPGE)", "Ecole d'Ingénieur": "écoles d'ingénieurs",
    "Ecole de Commerce": "écoles de commerce", "IFSI": "IFSI (soins infirmiers)",
    "EFTS": "formations du travail social (EFTS)", "Autre formation": "autres formations",
}


def departements() -> list:
    """Départements présents dans Parcoursup 2025, triés sans tenir compte des accents."""
    deps = [d for d in formations_reduites()["dep_lib"].unique() if d.strip()]
    return sorted(deps, key=normaliser)


def region_du_departement(departement):
    """Région Parcoursup d'un département, ou None si inconnu."""
    if not departement:
        return None
    df = formations_reduites()
    regions = df.loc[df["dep_lib"] == departement, "region_etab_aff"]
    regions = [r for r in regions.unique() if r.strip()]
    return regions[0] if regions else None


def formations_du_departement(departement) -> dict:
    """{type Fili: nombre de formations} dans le département (RÉEL, Parcoursup 2025)."""
    if not departement:
        return {}
    df = formations_reduites()
    comptes = df.loc[df["dep_lib"] == departement, "Fili"].value_counts()
    return {fili: int(n) for fili, n in comptes.items() if fili.strip()}


def phrase_departement(departement) -> str:
    """« Dans ton département, Parcoursup 2025 recense : … » ; vide si inconnu."""
    comptes = formations_du_departement(departement)
    if not comptes:
        return ""
    details = joindre(f"{n} {NOMS_FILI.get(f, f)}" for f, n in comptes.items())
    return f"Dans ton département, Parcoursup 2025 recense : {details} (RÉEL, hors apprentissage)."
