"""Bloc « Lieu » (facultatif, proposé sur l'écran des formations) — propriétaire : Pablo.

Facultatif, mais une fois commencé toutes ses questions sont obligatoires (bloc_complet).
Jamais d'adresse : code postal et commune seulement (arrondissement pour Paris, Lyon, Marseille).
Le département est déduit du code postal (engine/distance.py) et n'est transmis au moteur
(clé geo_departement) que quand le bloc est complet (voir engine.questionnaires.reponses_depuis).
Effets (HYPOTHÈSE de l'équipe) : établissements triés par distance (km, à vol d'oiseau) ;
trajet maximum (si tu restes chez tes parents) et « autre région : non » masquent les plus loin
(filtrer_etablissements) ; geo_equivalent_ailleurs : formations équivalentes proposées quand la formation
choisie n'existe pas dans ton département (formations_equivalentes).
Départements, régions, filières, coordonnées GPS : Parcoursup 2025 (RÉEL).
"""

from engine import distance
from engine.questionnaires.commun import CHOIX, LISTE, TEXTE, question, valeur
from engine.questionnaires.geographie import TRAJETS

ID = "lieu"
TITRE = "Où veux-tu étudier ?"
OBJECTIF = "Pour voir les écoles près de chez toi. On ne demande jamais ton adresse."

OUI, NON, PEU_IMPORTE = "Oui", "Non", "Peu importe"
NB_EQUIVALENTES = 10
CLE_CODE_POSTAL, CLE_COMMUNE = "geo_code_postal", "geo_commune"

QUESTIONS = [
    question(CLE_CODE_POSTAL, "Ton code postal", TEXTE,
             "Pour savoir dans quel département tu habites. Pas d'adresse."),
    question(CLE_COMMUNE, "Ta commune (ou ton arrondissement)", LISTE,
             "Pour calculer la distance jusqu'aux écoles, depuis le centre de ta commune."),
    question("geo_rester_parents", "Veux-tu rester vivre chez tes parents ?", CHOIX,
             "Si oui, on garde les écoles à une distance compatible avec ton temps de trajet ; "
             "sinon, celles avec internat remontent.", [OUI, NON]),
    question("geo_autre_region", "Pourrais-tu étudier dans une autre région ?", CHOIX,
             "Si non, on masque les écoles hors de ta région.", [OUI, NON, PEU_IMPORTE]),
    question("geo_temps_trajet_max", "Combien de temps de trajet accepterais-tu chaque jour ?", CHOIX,
             "Converti en distance à vol d'oiseau (HYPOTHÈSE) si tu restes chez tes parents.", TRAJETS),
    question("geo_equivalent_ailleurs",
             "Si une formation n'existe pas près de chez toi, veux-tu voir des formations équivalentes ?",
             CHOIX, "On te propose alors des formations du même type et de la même filière, les plus proches "
             "d'abord.", [OUI, NON]),
]
CLES = [q["cle"] for q in QUESTIONS]

# Temps de trajet → distance maximale à vol d'oiseau (HYPOTHÈSE de l'équipe, environ 50 km/h de moyenne).
KM_PAR_TRAJET = {TRAJETS[0]: 25, TRAJETS[1]: 50}
ETIQUETTE_KM = "HYPOTHÈSE : moins de 30 min ≈ 25 km, jusqu'à 1 h ≈ 50 km à vol d'oiseau"


def departement(reponses: dict) -> str | None:
    """Département déduit du code postal (même si le bloc n'est pas fini)."""
    return distance.departement_du_code_postal(valeur(reponses, CLE_CODE_POSTAL) or "")


def reponse_valide(cle: str, reponses: dict) -> bool:
    v = valeur(reponses, cle)
    if v is None:
        return False
    if cle == CLE_CODE_POSTAL:
        return departement(reponses) is not None
    if cle == CLE_COMMUNE:
        dep = departement(reponses)
        return bool(dep) and v in distance.communes_du_departement(dep)
    q = next(q for q in QUESTIONS if q["cle"] == cle)
    return v in q["options"]


def bloc_commence(reponses: dict) -> bool:
    return any(valeur(reponses, c) is not None for c in CLES)


def manquantes(reponses: dict) -> list:
    """Questions du bloc pas (ou mal) remplies, dans l'ordre."""
    return [q for q in QUESTIONS if not reponse_valide(q["cle"], reponses)]


def bloc_complet(reponses: dict) -> bool:
    return not manquantes(reponses)


def reponses_moteur(reponses: dict) -> dict:
    """Clés transmises au moteur : rien tant que le bloc n'est pas complet (toutes obligatoires)."""
    if not bloc_complet(reponses):
        return {c: None for c in CLES} | {"geo_departement": None}
    return {c: valeur(reponses, c) for c in CLES} | {"geo_departement": departement(reponses)}


def lieu_rempli(reponses: dict) -> bool:
    """Réponses du moteur (après reponses_moteur) : le département est connu."""
    return bool(valeur(reponses, "geo_departement"))


def origine(reponses: dict) -> tuple | None:
    """Centre (lat, lon) de la commune, sinon du département (HYPOTHÈSE) ; None sans lieu."""
    dep = valeur(reponses, "geo_departement")
    return distance.centre(dep, valeur(reponses, CLE_COMMUNE)) if dep else None


def rayon_km(reponses: dict) -> int | None:
    """Distance maximale : seulement si l'élève reste chez ses parents (trajet quotidien)."""
    if valeur(reponses, "geo_rester_parents") != OUI:
        return None
    return KM_PAR_TRAJET.get(valeur(reponses, "geo_temps_trajet_max"))


def ajouter_distances(lignes: list[dict], reponses: dict) -> list[dict]:
    """Ajoute distance_km à chaque ligne (None sans GPS) et trie : les plus proches d'abord.

    Sans GPS : après celles qui en ont, dans l'ordre de proximité (département, région, ailleurs).
    """
    depart = origine(reponses)
    for l in lignes:
        l["distance_km"] = distance.distance_km(l.get("cod_aff_form", ""), depart)
    return sorted(lignes, key=lambda l: (l["distance_km"] is None, l["distance_km"] or 0,
                                         l.get("rang_proximite", 2), -l.get("score", 0)))


def filtrer_etablissements(lignes: list[dict], reponses: dict) -> tuple[list[dict], int]:
    """(établissements gardés, nombre masqués) selon le trajet et l'autre région acceptés.

    Trajet (si chez tes parents) : distance ≤ rayon ; sans GPS, gardé s'il est dans ton département.
    Autre région « Non » : ta région seulement. Si rien n'est assez proche, on garde tout (0 masqué).
    """
    if not lieu_rempli(reponses):
        return lignes, 0
    rayon = rayon_km(reponses)
    region_seule = valeur(reponses, "geo_autre_region") == NON

    def garde(l):
        if region_seule and l.get("rang_proximite", 2) > 1:
            return False
        if rayon is None:
            return True
        km = l.get("distance_km")
        return km <= rayon if km is not None else l.get("rang_proximite", 2) == 0

    proches = [l for l in lignes if garde(l)]
    if not proches:
        return lignes, 0
    return proches, len(lignes) - len(proches)


def formations_equivalentes(libelle: str, reponses: dict, donnees: dict | None = None) -> list[dict]:
    """Formations du même type (Fili) et de la même filière qu'un intitulé absent du département.

    [] si : pas de département, réponse « Non » ou vide à geo_equivalent_ailleurs, ou intitulé présent
    dans le département. Tri : distance (km), puis proximité. Une ligne par intitulé (son établissement
    le plus proche), NB_EQUIVALENTES au plus.
    """
    from engine.metiers import (
        _contexte, _ligne_etablissement, charger_formations_metier, evaluer_formation, normaliser_choix,
    )

    if valeur(reponses, "geo_equivalent_ailleurs") != OUI or not lieu_rempli(reponses) or not libelle:
        return []
    donnees = donnees or charger_formations_metier()
    formations = donnees["formations"]
    actives, dep, region = _contexte(reponses, donnees)
    meme = formations[formations["LIB_FOR_VOE_INS"] == libelle]
    if meme.empty or (meme["dep_lib"].map(normaliser_choix) == dep).any():
        return []
    filis, filieres = set(meme["Fili"]), set(meme["fil_lib_voe_acc"]) - {""}
    candidats = formations[formations["Fili"].isin(filis) & formations["fil_lib_voe_acc"].isin(filieres)
                           & (formations["LIB_FOR_VOE_INS"] != libelle)]
    lignes = ajouter_distances([_ligne_etablissement(ligne, evaluer_formation(ligne, actives, dep, region))
                                for _, ligne in candidats.iterrows()], reponses)
    meilleures = {}
    for r in lignes:  # déjà triées : la première de chaque intitulé est la plus proche
        meilleures.setdefault(r["formation"], r)
    return list(meilleures.values())[:NB_EQUIVALENTES]
