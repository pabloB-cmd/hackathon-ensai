"""Questions 6 à 15 du quiz de départ (avant le swipe) — propriétaire : Pablo.

Les questions 1 à 5 (pseudo et âge, situation, diplômes, spécialités, ce que tu cherches) sont dans
engine/demarrage.py ; l'ordre complet des 15 écrans aussi (demarrage.ETAPES).
Ici : une question par écran, toutes facultatives (« Passer »). Chaque réponse est stockée dans
st.session_state[<clé>] : le moteur les lit, ne pas renommer les clés ni les valeurs.
Les libellés affichés (courts, avec emoji) sont dans LIBELLES ; la valeur enregistrée ne change pas.
Effets (HYPOTHÈSE de l'équipe, voir engine/effets_qcm.py) : ordre des métiers (data/liens_questionnaire_metiers.csv,
engine/score_metiers.py), des formations (data/liens_questionnaire_formations.csv) et « Mes opportunités ».
Ce n'est pas un test psychologique : ce sont des préférences déclarées.
"""

from engine.questionnaires.commun import CHOIX, MULTI, liste, question, valeur
from engine.questionnaires.interets import MATIERES, libelle_matiere
from engine.questionnaires.personnalite import AUTONOME, ENCADRE, MELANGE, PRATIQUE, THEORIE

ID = "general"
TITRE = "Quelques questions sur toi"
NE_SAIS_PAS = "Je ne sais pas encore"

# Qualité de vie (qualite_vie)
EQUILIBRE = "Un bon équilibre entre travail et vie perso"
RYTHME_SOUTENU = "Un rythme soutenu, des responsabilités"
HORAIRES_FIXES = "Des horaires fixes, de la stabilité"
VOYAGES = "Voyager pour le travail"
QUALITES_VIE = [EQUILIBRE, RYTHME_SOUTENU, HORAIRES_FIXES, VOYAGES]

# Dans 1 an (ambition_court_terme) : une seule réponse
COURT_ETUDES = "Être en études après le bac"
COURT_ALTERNANCE = "Être en alternance (payé·e en étudiant)"
COURT_TRAVAILLER = "Commencer à travailler vite"
COURT_CONCOURS = "Préparer un concours ou une prépa"
COURTS_TERMES = [COURT_ETUDES, COURT_ALTERNANCE, COURT_TRAVAILLER, COURT_CONCOURS, NE_SAIS_PAS]

# Dans 10 ans (ambition_long_terme) : 2 réponses au plus
LONG_DIRIGER = "Diriger une équipe"
LONG_EXPERT = "Être expert·e dans mon domaine"
LONG_AIDER = "Aider les autres au quotidien"
LONG_SALAIRE = "Bien gagner ma vie"
LONG_STABILITE = "Avoir un emploi stable"
LONGS_TERMES = [LONG_DIRIGER, LONG_EXPERT, LONG_AIDER, LONG_SALAIRE, LONG_STABILITE]

# Être payé vite ou études longues (remuneration_rapide) → clés du moteur (voir reponses_derivees).
REMU_COURTES = "Oui : des études courtes, puis travailler"
REMU_ALTERNANCE = "Oui : en alternance, payé·e pendant mes études"
REMU_LONGUES = "Non : je peux faire des études longues"
REMUNERATIONS = [REMU_COURTES, REMU_ALTERNANCE, REMU_LONGUES, NE_SAIS_PAS]
DERIVEES = {
    REMU_COURTES: {"ambition_duree": "2 ans"},
    REMU_ALTERNANCE: {"famille_travailler": "Oui"},
    REMU_LONGUES: {"ambition_duree": "5 ans"},
}

# Coût des études (famille_cout) et bourse (famille_boursier), sur le même écran. Aucun montant demandé.
COUT_OK, COUT_SURVEILLER, COUT_FREIN, COUT_NSP = "Pas un problème", "À surveiller", "Un vrai frein", "Je ne sais pas"
COUTS = [COUT_OK, COUT_SURVEILLER, COUT_FREIN, COUT_NSP]
OUI, NON, NSP = "Oui", "Non", "Je ne sais pas"
BOURSIER = [OUI, NON, NSP]

QUESTION_BOURSIER = question(
    "famille_boursier", "Es-tu (ou seras-tu) boursier·e ?", CHOIX,
    "Si oui ou si tu ne sais pas, on te montre où vérifier tes droits aux bourses.", BOURSIER)

QUESTIONS = [
    question("interets_matieres_aimees", "Quelles matières aimes-tu ?", MULTI,
             "Les métiers liés à ces matières remontent dans ta liste.", MATIERES),
    question("matieres_difficiles", "Quelles matières trouves-tu difficiles ?", MULTI,
             "Les métiers qui demandent surtout ces matières descendent un peu (pas exclus).", MATIERES),
    question("perso_pratique_theorie", "Tu apprends mieux…", CHOIX,
             "Certaines formations sont très concrètes (BTS, BUT), d'autres plus théoriques (licence, prépa).",
             [PRATIQUE, THEORIE, MELANGE]),
    question("perso_encadrement", "Pour étudier, tu préfères…", CHOIX,
             "Le suivi varie beaucoup : petites classes en BTS, BUT ou prépa, plus d'autonomie à l'université.",
             [ENCADRE, AUTONOME, "Ça dépend"]),
    question("perso_seul_groupe", "Tu travailles mieux…", CHOIX,
             "Certains métiers se font surtout en équipe, d'autres plutôt seul·e.",
             ["Seul·e", "En groupe", "Les deux"]),
    question("qualite_vie", "Plus tard, quelle vie de travail veux-tu ?", MULTI,
             "Pour mettre en avant les métiers qui vont dans ce sens.", QUALITES_VIE, max=2),
    question("ambition_court_terme", "Dans 1 an, tu te vois…", CHOIX,
             "Un objectif proche aide à choisir la prochaine étape.", COURTS_TERMES),
    question("ambition_long_terme", "Dans 10 ans, tu te vois…", MULTI,
             "Un objectif lointain aide à repérer les métiers qui y mènent.", LONGS_TERMES, max=2),
    question("remuneration_rapide", "Être payé·e vite ou faire des études longues ?", CHOIX,
             "Pour mettre en avant les études courtes ou l'alternance si besoin. On ne demande aucun montant.",
             REMUNERATIONS),
    question("famille_cout", "Le coût des études, pour toi, c'est…", CHOIX,
             "Pour te montrer des aides et des formations qui restent accessibles. On ne demande aucun montant "
             "ni les revenus de ta famille.", COUTS, complement=QUESTION_BOURSIER),
]
COMPLEMENTS = [q["complement"] for q in QUESTIONS if q.get("complement")]

# Libellés affichés : courts, avec emoji (la valeur enregistrée reste la clé du dictionnaire).
LIBELLES = {
    PRATIQUE: "🔧 En pratiquant, du concret", THEORIE: "📖 En comprenant la théorie",
    MELANGE: "⚖️ Un mélange des deux",
    ENCADRE: "🧑‍🏫 Être suivi·e de près", AUTONOME: "🚀 Être autonome", "Ça dépend": "🤷 Ça dépend",
    "Seul·e": "🙋 Seul·e", "En groupe": "👥 En groupe", "Les deux": "🔁 Les deux",
    EQUILIBRE: "⚖️ Équilibre travail / vie perso", RYTHME_SOUTENU: "🔥 Rythme soutenu, responsabilités",
    HORAIRES_FIXES: "🕘 Horaires fixes, stabilité", VOYAGES: "✈️ Voyager pour le travail",
    COURT_ETUDES: "🎓 En études", COURT_ALTERNANCE: "💼 En alternance", COURT_TRAVAILLER: "💶 Au travail",
    COURT_CONCOURS: "📝 En prépa ou en concours", NE_SAIS_PAS: "🤷 Je ne sais pas encore",
    LONG_DIRIGER: "👑 Diriger (une équipe, une entreprise)", LONG_EXPERT: "🔬 Expert·e dans mon domaine",
    LONG_AIDER: "🤝 Utile aux autres, à la planète", LONG_SALAIRE: "💰 Bien gagner ma vie",
    LONG_STABILITE: "🛡️ Un emploi stable",
    REMU_COURTES: "⚡ Études courtes, puis travailler", REMU_ALTERNANCE: "💼 Alternance, payé·e en étudiant",
    REMU_LONGUES: "🎓 Études longues, ça me va",
    COUT_OK: "🟢 Pas un problème", COUT_SURVEILLER: "🟠 À surveiller", COUT_FREIN: "🔴 Un vrai frein",
    COUT_NSP: "🤷 Je ne sais pas",
    OUI: "✅ Oui", NON: "❌ Non",
}


def libelle(cle: str, option: str) -> str:
    """Texte affiché pour une option (matières : emoji + nom)."""
    if cle in ("interets_matieres_aimees", "matieres_difficiles"):
        return libelle_matiere(option)
    if cle == "famille_boursier" and option == NSP:
        return "🤷 Je ne sais pas"
    return LIBELLES.get(option, option)


def question_par_cle(cle: str) -> dict | None:
    return next((q for q in QUESTIONS + COMPLEMENTS if q["cle"] == cle), None)


def reponses_derivees(reponses: dict) -> dict:
    """Clés du moteur déduites de remuneration_rapide (ambition_duree, famille_travailler)."""
    return dict(DERIVEES.get(valeur(reponses, "remuneration_rapide"), {}))


def a_repondu(reponses: dict) -> bool:
    """Au moins une réponse aux questions 6 à 15."""
    return any(liste(reponses, q["cle"]) for q in QUESTIONS + COMPLEMENTS)
