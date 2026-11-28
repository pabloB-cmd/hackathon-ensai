"""Questionnaire 2 — Environnement géographique — propriétaire : Pablo.

Objectif : savoir ce qui est accessible maintenant, et ce qui le serait avec un accompagnement.
Jamais d'adresse : seulement le département. Départements et régions tirés de
data/formations.csv (RÉEL, Parcoursup 2025).
"""

from engine.profil import normaliser
from engine.questionnaires.commun import (
    CHOIX, DUREE, LISTE, MULTI, en_minuscule, formations_reduites, joindre, liste, question, valeur,
)

ID = "geographie"
TITRE = "Environnement géographique"
OBJECTIF = "Savoir ce qui est accessible depuis chez toi, et ce qui le serait avec un coup de pouce."

# geo_type_lieu et geo_infrastructures ont été retirées : aucune donnée ne permettait de les relier
# aux métiers ou aux formations. Le nombre de formations du département est affiché d'office.
TRANSPORTS = ["À pied / vélo", "Bus / tram / métro", "Train", "Voiture", "Peu de transports disponibles"]
PEU_TRANSPORTS = "Peu de transports disponibles"
TRAJETS = ["Moins de 30 min", "Jusqu'à 1 h", "Plus d'1 h"]
PRES, DEPARTEMENT, REGION, FRANCE, ETRANGER = (
    "Près de chez moi", "Mon département", "Ma région", "Partout en France", "À l'étranger")
MOBILITES = [PRES, DEPARTEMENT, REGION, FRANCE, ETRANGER]
LOGEMENTS = ["Oui", "Oui, avec une aide", "Non", "Je ne sais pas"]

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


QUESTIONS = [
    question("geo_departement", "Dans quel département habites-tu ?", LISTE,
             "Pour te montrer d'abord les formations proches. On ne demande jamais ton adresse.",
             departements()),
    question("geo_transports", "Comment te déplaces-tu ?", MULTI,
             "Pour savoir quelles formations sont faciles à rejoindre au quotidien.", TRANSPORTS),
    question("geo_temps_trajet_max", "Combien de temps de trajet par jour accepterais-tu pour tes études ?",
             CHOIX, "Un trajet trop long fatigue : on en tient compte pour parler de « proche ».", TRAJETS),
    question("geo_mobilite", "Jusqu'où es-tu prêt·e à aller pour tes études ?", CHOIX,
             "Pour trier l'explorateur : proche d'abord, puis plus loin si tu es d'accord.", MOBILITES),
    question("geo_logement", "Pourrais-tu te loger loin de chez toi ?", CHOIX,
             "Si un logement est possible avec une aide, on te montre aussi des formations plus loin "
             "et des pistes de logement.", LOGEMENTS),
]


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


def resume(reponses: dict) -> dict:
    retient, change = [], []
    dep = valeur(reponses, "geo_departement")
    region = region_du_departement(dep)
    mobilite = valeur(reponses, "geo_mobilite")
    logement = valeur(reponses, "geo_logement")

    if dep:
        retient.append(f"Tu habites dans le département : {dep}" + (f" ({region})." if region else "."))
    if valeur(reponses, "geo_temps_trajet_max"):
        retient.append(f"Trajet quotidien acceptable : {en_minuscule(valeur(reponses, 'geo_temps_trajet_max'))}.")
    if mobilite:
        retient.append(f"Tu es prêt·e à aller : {en_minuscule(mobilite)}.")

    lieu = dep or "chez toi"
    if mobilite in (PRES, DEPARTEMENT):
        change.append(f"L'explorateur montrera d'abord les formations de {lieu}.")
    elif mobilite == REGION:
        change.append(f"L'explorateur montrera d'abord les formations de {region or 'ta région'}.")
    elif mobilite in (FRANCE, ETRANGER):
        change.append(f"Toute la France reste affichée, en commençant par {lieu}.")
    if mobilite == ETRANGER:
        change.append("Les métiers à dimension internationale remontent un peu (HYPOTHÈSE). Les données "
                      "Parcoursup ne couvrent que la France : formations à l'étranger, information non disponible.")
    if logement == "Oui, avec une aide":
        change.append("Les formations plus loin restent visibles comme « envisageables avec un logement "
                      "étudiant », et des pistes logement apparaissent dans « Mes opportunités ».")
    if PEU_TRANSPORTS in liste(reponses, "geo_transports"):
        change.append("Peu de transports : des pistes d'aide à la mobilité apparaissent dans « Mes opportunités ».")

    comptes = formations_du_departement(dep)
    if comptes:
        details = joindre(f"{n} {NOMS_FILI.get(f, f)}" for f, n in comptes.items())
        change.append(f"Dans ton département, Parcoursup 2025 recense : {details} "
                      "(RÉEL, hors apprentissage).")

    if not retient:
        retient.append("Tu n'as encore rien indiqué : c'est facultatif.")
    if not change:
        change.append("Rien ne change : l'explorateur affiche toute la France.")
    return {"retient": retient, "change": change}
