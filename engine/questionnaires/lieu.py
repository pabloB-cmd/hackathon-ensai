"""Bloc « Lieu » (facultatif, proposé sur l'écran des formations) — propriétaire : Pablo.

Jamais d'adresse : seulement le département. Les établissements ne s'affichent que si le département
est indiqué. Effets (HYPOTHÈSE de l'équipe) : ordre des établissements via
data/liens_questionnaire_formations.csv ; trajet et autre région : établissements trop loin masqués
(filtrer_etablissements) ; geo_equivalent_ailleurs : formations équivalentes proposées
quand la formation choisie n'existe pas dans le département (formations_equivalentes).
Départements, régions, filières : Parcoursup 2025 (RÉEL).
"""

from engine.questionnaires.commun import CHOIX, LISTE, question, valeur
from engine.questionnaires.geographie import TRAJETS, departements

ID = "lieu"
TITRE = "Où veux-tu étudier ?"
OBJECTIF = "Pour voir les écoles près de chez toi. On ne demande jamais ton adresse."

OUI, NON, PEU_IMPORTE = "Oui", "Non", "Peu importe"
NB_EQUIVALENTES = 10

QUESTIONS = [
    question("geo_departement", "Dans quel département habites-tu ?", LISTE,
             "Pour te montrer d'abord les écoles proches. On ne demande jamais ton adresse.", departements()),
    question("geo_rester_parents", "Veux-tu rester vivre chez tes parents ?", CHOIX,
             "Si oui, les écoles de ton département passent en premier ; sinon, celles avec internat remontent.",
             [OUI, NON]),
    question("geo_autre_region", "Pourrais-tu étudier dans une autre région ?", CHOIX,
             "Si non, les écoles de ta région passent avant les autres.", [OUI, NON, PEU_IMPORTE]),
    question("geo_temps_trajet_max", "Combien de temps de trajet accepterais-tu chaque jour ?", CHOIX,
             "Un trajet court favorise ton département, jusqu'à 1 h ta région.", TRAJETS),
    question("geo_equivalent_ailleurs",
             "Si une formation n'existe pas près de chez toi, veux-tu voir des formations équivalentes ?",
             CHOIX, "On te propose alors des formations du même type et de la même filière, les plus proches "
             "d'abord.", [OUI, NON]),
]


def lieu_rempli(reponses: dict) -> bool:
    """Le bloc Lieu compte comme rempli dès que le département est indiqué."""
    return bool(valeur(reponses, "geo_departement"))


# Proximité maximale (rang_proximite de engine.metiers : 0 département, 1 région, 2 ailleurs). HYPOTHÈSE.
RANG_MAX_TRAJET = {TRAJETS[0]: 0, TRAJETS[1]: 1}


def rang_max(reponses: dict) -> int | None:
    """Rang de proximité le plus loin accepté (trajet, autre région), ou None (pas de limite)."""
    limites = [RANG_MAX_TRAJET.get(valeur(reponses, "geo_temps_trajet_max"))]
    if valeur(reponses, "geo_autre_region") == NON:
        limites.append(1)
    limites = [x for x in limites if x is not None]
    return min(limites) if limites and lieu_rempli(reponses) else None


def filtrer_etablissements(lignes: list[dict], reponses: dict) -> tuple[list[dict], int]:
    """(établissements gardés, nombre masqués) selon le trajet et l'autre région acceptés.

    Si aucun établissement n'est assez proche, on les garde tous (0 masqué) : rien n'est caché sans solution.
    """
    limite = rang_max(reponses)
    if limite is None:
        return lignes, 0
    proches = [l for l in lignes if l.get("rang_proximite", 2) <= limite]
    if not proches:
        return lignes, 0
    return proches, len(lignes) - len(proches)


def formations_equivalentes(libelle: str, reponses: dict, donnees: dict | None = None) -> list[dict]:
    """Formations du même type (Fili) et de la même filière qu'un intitulé absent du département.

    [] si : pas de département, réponse « Non » ou vide à geo_equivalent_ailleurs, ou intitulé présent
    dans le département. Tri : score des réponses puis proximité (département, région, ailleurs).
    Une ligne par intitulé (son meilleur établissement), NB_EQUIVALENTES au plus.
    """
    from engine.metiers import (
        _cle_tri, _contexte, _ligne_etablissement, charger_formations_metier, evaluer_formation, normaliser_choix,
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
    meilleures = {}
    for _, ligne in candidats.iterrows():
        r = _ligne_etablissement(ligne, evaluer_formation(ligne, actives, dep, region))
        if r["formation"] not in meilleures or _cle_tri(r) < _cle_tri(meilleures[r["formation"]]):
            meilleures[r["formation"]] = r
    return sorted(meilleures.values(), key=_cle_tri)[:NB_EQUIVALENTES]
