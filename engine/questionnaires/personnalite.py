"""Questionnaire 4 — Personnalité et façon d'apprendre — propriétaire : Pablo.

Objectif : trouver l'environnement où l'élève peut s'épanouir. Ce ne sont que des préférences
déclarées, pas un test psychologique. Liens préférence → type de formation : HYPOTHÈSE de l'équipe.
"""

from engine.questionnaires.commun import (
    CHOIX, DUREE, MULTI, en_minuscule, joindre, liste, question, valeur,
)

ID = "personnalite"
TITRE = "Personnalité et façon d'apprendre"
OBJECTIF = "Trouver le cadre d'études où tu pourrais te sentir bien. Pas un test : tes préférences."

PRATIQUE, THEORIE, MELANGE = "En faisant, avec du concret", "En comprenant la théorie", "Un mélange des deux"
ENCADRE, AUTONOME = "Être très encadré·e (petites classes, suivi)", "Être autonome"
SOCIAL_RESERVE, SOCIAL_TIMIDE = "Réservé·e au début", "Timide"
RYTHME_LENT = "Beaucoup de temps et de répétitions"
ORGA_DIFFICILE = "J'ai du mal"
ABANDON = "J'ai tendance à laisser tomber"
QUALITES = ["Curieux·se", "Créatif·ve", "Persévérant·e", "Rigoureux·se", "À l'écoute", "Leader",
            "Manuel·le", "Sportif·ve"]

QUESTIONS = [
    question("perso_pratique_theorie", "Tu apprends mieux…", CHOIX,
             "Certaines formations sont très concrètes (BTS, BUT), d'autres plus théoriques (licence, prépa).",
             [PRATIQUE, THEORIE, MELANGE]),
    question("perso_encadrement", "Tu préfères…", CHOIX,
             "Le suivi varie beaucoup : petites classes en BTS, BUT ou prépa, plus d'autonomie à l'université.",
             [ENCADRE, AUTONOME, "Ça dépend"]),
    question("perso_seul_groupe", "Tu travailles mieux…", CHOIX,
             "Certaines formations font beaucoup de projets en groupe.", ["Seul·e", "En groupe", "Les deux"]),
    question("perso_social", "En groupe, tu es plutôt…", CHOIX,
             "Pour te conseiller un cadre où tu te sentiras à l'aise, pas pour te juger.",
             ["À l'aise, je parle facilement", SOCIAL_RESERVE, SOCIAL_TIMIDE]),
    question("perso_rythme", "Pour comprendre une nouvelle notion, il te faut…", CHOIX,
             "Chacun son rythme : si tu as besoin de temps, le tutorat peut aider.",
             ["Peu de temps", "Un temps normal", RYTHME_LENT]),
    question("perso_organisation", "Pour t'organiser dans ton travail, tu es…", CHOIX,
             "Dans le supérieur, il faut souvent s'organiser seul : on te signale les cadres plus guidés.",
             ["Très organisé·e", "Ça dépend des périodes", ORGA_DIFFICILE]),
    question("perso_travail", "Face à une matière difficile, tu…", CHOIX,
             "Pour te proposer des aides adaptées (tutorat, travail en groupe).",
             ["Je travaille jusqu'à y arriver", "Je demande de l'aide", ABANDON]),
    question("perso_qualites", "Ce qui te décrit le mieux ? (3 au maximum)", MULTI,
             "Tes qualités aident à voir dans quel environnement tu peux t'épanouir.", QUALITES, max=3),
]

# Préférence → types Parcoursup (colonne Fili) à mettre en avant. HYPOTHÈSE de l'équipe.
TYPES_PAR_REPONSE = {
    PRATIQUE: ["BTS", "BUT"],
    THEORIE: ["Licence", "CPGE"],
    ENCADRE: ["BTS", "BUT", "CPGE"],
    AUTONOME: ["Licence"],
}


def types_favorises(reponses: dict) -> list:
    """Types de formations (codes Fili) à mettre en avant ; [] si pas de préférence."""
    types = []
    for cle in ("perso_pratique_theorie", "perso_encadrement"):
        for t in TYPES_PAR_REPONSE.get(valeur(reponses, cle), []):
            if t not in types:
                types.append(t)
    return types


def conseils(reponses: dict) -> list:
    """Conseils d'accompagnement, formulés comme des pistes."""
    c = []
    if valeur(reponses, "perso_pratique_theorie") == PRATIQUE:
        c.append("Tu apprends en faisant : l'alternance peut aussi te convenir.")
    if valeur(reponses, "perso_social") in (SOCIAL_RESERVE, SOCIAL_TIMIDE):
        c.append("Les petites promotions (BTS, BUT, certaines écoles) peuvent te convenir.")
    if valeur(reponses, "perso_rythme") == RYTHME_LENT or valeur(reponses, "perso_travail") == ABANDON:
        c.append("Le tutorat et le travail en petit groupe peuvent t'aider à avancer à ton rythme.")
    if valeur(reponses, "perso_organisation") == ORGA_DIFFICILE:
        c.append("Une formation avec un emploi du temps encadré peut t'aider à t'organiser.")
    return c


NOMS_TYPES = {"BTS": "BTS", "BUT": "BUT", "Licence": "licence (université)", "CPGE": "prépa (CPGE)"}


def resume(reponses: dict) -> dict:
    retient = []
    for cle, debut in [("perso_pratique_theorie", "Tu apprends mieux"), ("perso_encadrement", "Tu préfères"),
                       ("perso_seul_groupe", "Tu travailles mieux")]:
        if valeur(reponses, cle):
            retient.append(f"{debut} : {en_minuscule(valeur(reponses, cle))}.")
    if liste(reponses, "perso_qualites"):
        retient.append(f"Tu te décris comme : {joindre(en_minuscule(q) for q in liste(reponses, 'perso_qualites'))}.")
    if not retient:
        retient.append("Tu n'as encore rien indiqué : c'est facultatif.")
    retient.append("Ce sont tes préférences déclarées, pas un test psychologique.")

    change = []
    types = types_favorises(reponses)
    if types:
        change.append("Types de formations mis en avant (HYPOTHÈSE) : "
                      + joindre(NOMS_TYPES.get(t, t) for t in types) + ".")
    change += conseils(reponses)
    if not change:
        change.append("Rien ne change : tous les types de formations restent affichés.")
    return {"retient": retient, "change": change}
