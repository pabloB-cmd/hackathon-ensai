"""QCM général (après le quiz de présentation, avant le swipe) — propriétaire : Pablo.

Une question par écran, toutes facultatives. Chaque réponse est stockée dans st.session_state[<clé>].
Effets (HYPOTHÈSE de l'équipe, voir engine/effets_qcm.py) : ordre des métiers (data/liens_questionnaire_metiers.csv,
engine/score_metiers.py) et des formations (data/liens_questionnaire_formations.csv).
Ce n'est pas un test psychologique : ce sont des préférences déclarées.
"""

from engine.questionnaires.commun import CHOIX, MULTI, liste, question, valeur
from engine.questionnaires.interets import MATIERES
from engine.questionnaires.personnalite import AUTONOME, ENCADRE, MELANGE, PRATIQUE, THEORIE

ID = "general"
TITRE = "Quelques questions sur toi"
OBJECTIF = "Pour classer les métiers et les formations selon tes envies. Tout est facultatif."

# Qualité de vie (qualite_vie)
EQUILIBRE = "Un bon équilibre entre travail et vie perso"
RYTHME_SOUTENU = "Un rythme soutenu, des responsabilités"
HORAIRES_FIXES = "Des horaires fixes, de la stabilité"
VOYAGES = "Voyager pour le travail"
QUALITES_VIE = [EQUILIBRE, RYTHME_SOUTENU, HORAIRES_FIXES, VOYAGES]

# Dans 1 an (ambition_court_terme)
COURT_ETUDES = "Être en études après le bac"
COURT_ALTERNANCE = "Être en alternance (payé·e en étudiant)"
COURT_TRAVAILLER = "Commencer à travailler vite"
COURT_CONCOURS = "Préparer un concours ou une prépa"
COURT_CESURE = "Faire une année de césure ou voyager"
NE_SAIS_PAS = "Je ne sais pas encore"
COURTS_TERMES = [COURT_ETUDES, COURT_ALTERNANCE, COURT_TRAVAILLER, COURT_CONCOURS, COURT_CESURE, NE_SAIS_PAS]

# Dans 10 ans (ambition_long_terme)
LONG_DIRIGER = "Diriger une équipe"
LONG_ENTREPRISE = "Avoir créé mon entreprise"
LONG_EXPERT = "Être expert·e dans mon domaine"
LONG_INTERNATIONAL = "Travailler à l'international"
LONG_PUBLIC = "Servir l'intérêt général (service public)"
LONG_ENVIRONNEMENT = "Agir pour l'environnement"
LONG_AIDER = "Aider les autres au quotidien"
LONG_SALAIRE = "Bien gagner ma vie"
LONG_STABILITE = "Avoir un emploi stable"
LONGS_TERMES = [LONG_DIRIGER, LONG_ENTREPRISE, LONG_EXPERT, LONG_INTERNATIONAL, LONG_PUBLIC,
                LONG_ENVIRONNEMENT, LONG_AIDER, LONG_SALAIRE, LONG_STABILITE, NE_SAIS_PAS]

# Rémunération rapide (remuneration_rapide) → clés du moteur déjà existantes (voir reponses_derivees).
REMU_COURTES = "Oui : des études courtes, puis travailler"
REMU_ALTERNANCE = "Oui : en alternance, payé·e pendant mes études"
REMU_LONGUES = "Non : je peux faire des études longues"
REMUNERATIONS = [REMU_COURTES, REMU_ALTERNANCE, REMU_LONGUES, NE_SAIS_PAS]
DERIVEES = {
    REMU_COURTES: {"ambition_duree": "2 ans"},
    REMU_ALTERNANCE: {"famille_travailler": "Oui"},
    REMU_LONGUES: {"ambition_duree": "5 ans"},
}

QUESTIONS = [
    question("interets_matieres_aimees", "Quelles matières aimes-tu ?", MULTI,
             "Les métiers liés à ces matières remontent dans ta liste.", MATIERES),
    question("matieres_difficiles", "Quelles matières trouves-tu difficiles ?", MULTI,
             "Les métiers qui demandent surtout ces matières descendent un peu (pas exclus).", MATIERES),
    question("perso_pratique_theorie", "Tu apprends mieux…", CHOIX,
             "Certaines formations sont très concrètes (BTS, BUT), d'autres plus théoriques (licence, prépa).",
             [PRATIQUE, THEORIE, MELANGE]),
    question("perso_encadrement", "Tu préfères…", CHOIX,
             "Le suivi varie beaucoup : petites classes en BTS, BUT ou prépa, plus d'autonomie à l'université.",
             [ENCADRE, AUTONOME, "Ça dépend"]),
    question("perso_seul_groupe", "Tu travailles mieux…", CHOIX,
             "Certains métiers se font surtout en équipe, d'autres plutôt seul·e.",
             ["Seul·e", "En groupe", "Les deux"]),
    question("qualite_vie", "Plus tard, quelle vie de travail recherches-tu ?", MULTI,
             "Pour mettre en avant les métiers qui vont dans ce sens.", QUALITES_VIE),
    question("ambition_court_terme", "Dans 1 an, tu aimerais…", MULTI,
             "Un objectif proche aide à choisir la prochaine étape.", COURTS_TERMES),
    question("ambition_long_terme", "Dans 10 ans, tu te vois…", MULTI,
             "Un objectif lointain aide à repérer les métiers qui y mènent.", LONGS_TERMES),
    question("remuneration_rapide", "As-tu besoin de gagner ta vie rapidement ?", CHOIX,
             "Pour mettre en avant les études courtes ou l'alternance si besoin. On ne demande aucun montant.",
             REMUNERATIONS),
]


def reponses_derivees(reponses: dict) -> dict:
    """Clés du moteur déduites de remuneration_rapide (ambition_duree, famille_travailler)."""
    return dict(DERIVEES.get(valeur(reponses, "remuneration_rapide"), {}))


def a_repondu(reponses: dict) -> bool:
    """Au moins une réponse au QCM général."""
    return any(liste(reponses, q["cle"]) for q in QUESTIONS)
