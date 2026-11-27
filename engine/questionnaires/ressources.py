"""Questionnaire 3 — Ressources et contraintes — propriétaire : Pablo.

Objectif : ne pas proposer un parcours intéressant mais inaccessible sans solution, et montrer
les solutions. Ton bienveillant, jamais de jugement. Aucun revenu en euros, aucun détail
familial au-delà de ces questions.
"""

from engine.questionnaires.commun import CHOIX, DUREE, question, valeur

ID = "ressources"
TITRE = "Ressources et contraintes"
OBJECTIF = "Repérer ce qui pourrait te freiner, pour te montrer les solutions qui existent."

COUTS = ["Pas un problème", "À surveiller", "Un vrai frein", "Je ne sais pas"]
OUI_NON_NSP = ["Oui", "Non", "Je ne sais pas"]
TRAVAILLER = ["Oui", "Peut-être", "Non"]
AIDE_DEMARCHES = ["Oui", "Un peu", "Non"]
EQUIPEMENTS = ["Oui, chez moi", "Seulement au lycée ou en bibliothèque", "Difficilement"]

QUESTIONS = [
    question("famille_cout", "Le coût des études, pour toi c'est…", CHOIX,
             "Pour te montrer des aides et des formations qui restent accessibles. "
             "On ne te demande aucun montant.", COUTS),
    question("famille_boursier", "Es-tu boursier·e (ou ta famille touche une bourse) ?", CHOIX,
             "Si oui ou si tu ne sais pas, on te montre où vérifier tes droits aux bourses.", OUI_NON_NSP),
    question("famille_travailler", "Devras-tu travailler pendant tes études ?", CHOIX,
             "L'alternance permet d'étudier tout en ayant un contrat : on la met en avant si besoin.",
             TRAVAILLER),
    question("famille_etudes_sup", "Quelqu'un de ta famille proche a-t-il fait des études après le bac ?",
             CHOIX, "Personne ne choisit seul : si tu manques de repères, des mentors peuvent t'aider.",
             OUI_NON_NSP),
    question("famille_aide_demarches",
             "Quelqu'un peut-il t'aider pour Parcoursup, les dossiers, les candidatures ?", CHOIX,
             "Les démarches sont longues : il existe de l'accompagnement gratuit si besoin.", AIDE_DEMARCHES),
    question("famille_equipement", "As-tu accès à un ordinateur et à internet pour travailler ?", CHOIX,
             "Pour te signaler des possibilités de prêt d'équipement si c'est compliqué.", EQUIPEMENTS),
    question("famille_prioritaire", "Ton lycée est-il en éducation prioritaire ou en quartier prioritaire ?",
             CHOIX, "Certains programmes d'accompagnement s'adressent à ces lycées.", OUI_NON_NSP),
]


def resume(reponses: dict) -> dict:
    from engine.opportunites import declencher, noms_types  # import local : évite un cycle

    retient = []
    if valeur(reponses, "famille_cout") in ("Un vrai frein", "À surveiller"):
        retient.append("Le coût des études compte pour toi : c'est important d'en tenir compte dès maintenant.")
    elif valeur(reponses, "famille_cout") == "Pas un problème":
        retient.append("Le coût des études n'est pas un frein pour toi.")
    if valeur(reponses, "famille_travailler") in ("Oui", "Peut-être"):
        retient.append("Tu devras peut-être travailler pendant tes études : beaucoup d'étudiants sont dans ce cas.")
    if valeur(reponses, "famille_etudes_sup") == "Non" or valeur(reponses, "famille_aide_demarches") == "Non":
        retient.append("Tu auras peut-être moins d'aide autour de toi pour les démarches : "
                       "d'autres personnes peuvent prendre le relais.")
    if valeur(reponses, "famille_equipement") == "Difficilement":
        retient.append("Travailler sur ordinateur n'est pas toujours simple pour toi.")
    if not retient:
        retient.append("Rien de particulier à signaler d'après tes réponses (tout est facultatif).")

    types = [t for t in declencher(reponses) if t]
    change = []
    if types:
        change.append(f"Pistes ajoutées dans « Mes opportunités » : {', '.join(noms_types(types))}.")
    if valeur(reponses, "famille_travailler") in ("Oui", "Peut-être"):
        change.append("Les formations courtes et l'alternance sont mises en avant dans l'explorateur.")
    if not change:
        change.append("Rien ne change dans tes pistes.")
    return {"retient": retient, "change": change}
