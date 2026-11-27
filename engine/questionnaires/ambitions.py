"""Questionnaire 5 — Ambitions et objectifs — propriétaire : Pablo.

Objectif : respecter les envies de l'élève, même si elles semblent loin de sa situation,
et trouver les opportunités méconnues pour y arriver.
Usage : durée maximale des formations, métiers cités cherchés dans les libellés Parcoursup,
inquiétudes → écran « Mes opportunités ».
"""

import re

from engine.questionnaires.commun import (
    CHOIX, DUREE, MULTI, TEXTE, TEXTE_OU_RIEN, en_minuscule, formations_reduites, joindre, liste,
    motif_mot, question, texte, valeur,
)

ID = "ambitions"
TITRE = "Ambitions et objectifs"
OBJECTIF = "Partir de tes envies, même lointaines, et trouver les chemins pour y arriver."

PAS_IDEE = "Pas encore d'idée"
DUREES = ["2 ans", "3 ans", "5 ans", "Plus", "Je ne sais pas"]
MOTEURS = ["Aider les autres", "Créer", "Entreprendre", "Voyager", "Comprendre le monde",
           "Bien gagner ma vie", "Être utile à la société", "La stabilité"]
INQUIETUDES = ["Mon niveau", "Le coût", "Partir loin", "Me tromper de voie", "Ne pas savoir quoi faire",
               "Manquer de confiance", "Rien de particulier"]

QUESTIONS = [
    question("ambition_metiers", "Des métiers t'attirent ?", TEXTE_OU_RIEN,
             "On cherche ces métiers dans les libellés des formations Parcoursup. "
             "Aucun rêve n'est « trop loin » : on cherche les chemins.", option_rien=PAS_IDEE),
    question("ambition_duree", "Combien d'années d'études envisages-tu ?", CHOIX,
             "Pour pouvoir masquer les formations plus longues que ce que tu envisages.", DUREES),
    question("ambition_moteur", "Ce qui te motive le plus ?", MULTI,
             "Tes motivations aident à expliquer tes pistes et à en discuter.", MOTEURS),
    question("ambition_court_terme", "Dans 1 an, tu aimerais…", TEXTE,
             "Un objectif proche aide à choisir la prochaine étape."),
    question("ambition_long_terme", "Dans 10 ans, tu te vois…", TEXTE,
             "Un objectif lointain aide à repérer les chemins, même les détours."),
    question("ambition_inquietude", "Qu'est-ce qui t'inquiète ou te freine ?", MULTI,
             "Chaque inquiétude a des solutions : on te les montre dans « Mes opportunités ».", INQUIETUDES),
]

DUREE_MAX = {"2 ans": 2, "3 ans": 3, "5 ans": 5}


def duree_max(reponses: dict):
    """Nombre d'années maximal envisagé, ou None (pas de filtre)."""
    return DUREE_MAX.get(valeur(reponses, "ambition_duree"))


def metiers_cites(reponses: dict) -> list:
    """« infirmier, vétérinaire ou pilote » → ["infirmier", "vétérinaire", "pilote"]."""
    t = texte(reponses, "ambition_metiers")
    if not t or t == PAS_IDEE:
        return []
    morceaux = re.split(r"[,;/\n]|\bet\b|\bou\b", t)
    return [m.strip(" .!?'\"") for m in morceaux if len(m.strip(" .!?'\"")) >= 3]


def formations_citant(metier: str) -> int:
    """Nombre de formations Parcoursup 2025 dont le libellé contient ce mot (RÉEL)."""
    if not metier or not metier.strip():
        return 0
    return int(formations_reduites()["libelle_norm"].str.contains(motif_mot(metier), regex=True).sum())


def resume(reponses: dict) -> dict:
    retient, change = [], []
    metiers = metiers_cites(reponses)
    if metiers:
        retient.append(f"Métiers qui t'attirent : {joindre(metiers)}.")
    elif texte(reponses, "ambition_metiers") == PAS_IDEE:
        retient.append("Pas encore de métier en tête : c'est très courant, et c'est pour ça que l'appli existe.")
    if valeur(reponses, "ambition_duree"):
        retient.append(f"Durée d'études envisagée : {en_minuscule(valeur(reponses, 'ambition_duree'))}.")
    if liste(reponses, "ambition_moteur"):
        retient.append(f"Ce qui te motive : {joindre(en_minuscule(m) for m in liste(reponses, 'ambition_moteur'))}.")
    for cle, debut in [("ambition_court_terme", "Dans 1 an"), ("ambition_long_terme", "Dans 10 ans")]:
        if texte(reponses, cle):
            retient.append(f"{debut} : « {texte(reponses, cle)} ».")

    if duree_max(reponses):
        change.append(f"L'explorateur pourra masquer les formations de plus de {duree_max(reponses)} ans.")
    for m in metiers[:5]:
        n = formations_citant(m)
        if n:
            change.append(f"« {m} » : {n} formations Parcoursup 2025 citent ce mot dans leur libellé (RÉEL).")
        else:
            change.append(f"« {m} » : aucun libellé Parcoursup ne cite ce mot exact ; "
                          "essaie un mot proche dans l'explorateur.")
    inquietudes = [i for i in liste(reponses, "ambition_inquietude") if i != "Rien de particulier"]
    if inquietudes:
        change.append("Des pistes pour lever tes inquiétudes apparaissent dans « Mes opportunités ».")

    if not retient:
        retient.append("Tu n'as encore rien indiqué : c'est facultatif.")
    if not change:
        change.append("Rien ne change dans tes pistes.")
    return {"retient": retient, "change": change}
