"""Point d'entrée Streamlit — propriétaire : Pablo.

Écrans pilotés par st.session_state["ecran"] (voir app/navigation.py) :
accueil → presentation (quiz de départ, 15 questions : app/quiz_depart.py) → quiz (swipe)
→ resultat (domaines ≥ 70 % de compatibilité) → metiers (10 max) → fiche_metier (10 formations max
+ bloc « Lieu ») → etablissements (10 max, seulement si le bloc Lieu est rempli),
plus, depuis la barre latérale (visible après l'accueil) : opportunites.
Aucune donnée personnelle conservée hors de la session du navigateur.
"""

import random
import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.accueil import ecran_accueil  # noqa: E402
from app.barre_laterale import afficher_barre_laterale  # noqa: E402
from app.navigation import ANCIENS_NOMS, aller_a  # noqa: E402
from app.opportunites import ecran_opportunites  # noqa: E402
from app.parcours import ecran_fiche_metier, ecran_formation, ecran_metiers  # noqa: E402
from app.precisions import effacer_precisions  # noqa: E402
from app.quiz_depart import ecran_presentation, effacer_reponses_questionnaires  # noqa: E402
from app.style import appliquer_style, carte, echapper, emoji_domaine  # noqa: E402
from engine.colonnes import A_COMPLETER  # noqa: E402
from engine.compatibilite import (  # noqa: E402
    MESSAGE_MOYEN, SEUIL_DOMAINE, domaines_compatibles,
)
from engine.demarrage import PSEUDO  # noqa: E402
from engine.questionnaires import interets as q_interets, reponses_depuis  # noqa: E402
from engine.profil import (  # noqa: E402
    BONUS_CARTES, BONUS_TEXTE, NOMS_TYPES, NON, OUI, PASSE, POIDS_PASSE_OUI, POIDS_PASSE_VUES, SEUIL_FIABLE,
    ajustements_texte, bonus_cartes, calculer_scores, cartes_comptees,
    charger_cartes, charger_domaines, charger_mots_cles, expliquer_domaine,
    meilleurs_domaines, ordre_cartes, rang_texte,
)

st.set_page_config(page_title="Chemins", page_icon="🧭", layout="wide")
appliquer_style()

NON_DISPONIBLE = "information non disponible"

MESSAGE_LIMITE = (
    "Ce sont des pistes, pas un verdict. Un quiz de quelques minutes ne mesure "
    "ni tes capacités ni ta personnalité."
)

MESSAGE_PEU_FIABLE = "Résultats peu fiables : réponds à quelques cartes de plus pour plus de précision"


@st.cache_data
def cartes():
    return charger_cartes()


@st.cache_data
def domaines():
    return charger_domaines()


@st.cache_data
def mots_cles():
    return charger_mots_cles()


@st.cache_data
def table_bonus():
    return q_interets.charger_bonus()

def initialiser():
    st.session_state.setdefault("ecran", "accueil")
    st.session_state.setdefault("etape", PSEUDO)
    st.session_state.setdefault("profil", {})
    st.session_state.setdefault("reponses", {})
    st.session_state.setdefault("index_carte", 0)
    st.session_state.setdefault("affiner", {})


def recommencer():
    for cle in ["ecran", "ecran_precedent", "quiz_fini", "domaine_choisi", "etape", "profil", "reponses",
                "index_carte", "affiner", "ordre_cartes", "presentation_finie", "pourcentages_domaines",
                "metier_choisi", "formation_choisie"]:
        st.session_state.pop(cle, None)
    for cle in [c for c in st.session_state if c.startswith("nb_metiers_")]:
        del st.session_state[cle]
    effacer_reponses_questionnaires()
    effacer_precisions()
    st.rerun()


def ordre_du_quiz():
    """Ordre mélangé et équilibré des cartes, tiré une fois par session (voir engine.profil.ordre_cartes)."""
    ids = cartes()["id"]
    ordre = st.session_state.get("ordre_cartes")
    if not ordre or sorted(ordre) != sorted(ids):
        ordre = st.session_state["ordre_cartes"] = ordre_cartes(cartes(), random.randrange(10**9))
    return ordre


def ecran_quiz():
    df = cartes()
    ordre = ordre_du_quiz()
    reponses = st.session_state["reponses"]
    restantes = [id_carte for id_carte in ordre if id_carte not in reponses]
    if not restantes:
        st.session_state["quiz_fini"] = True
        aller_a("resultat")
        return
    id_carte = restantes[0]
    texte = df.loc[df["id"] == id_carte, "texte"].iloc[0]
    total = len(ordre)
    nb = total - len(restantes)
    st.progress(nb / total, text=f"{nb} / {total} cartes")
    st.markdown('<div class="sur-titre">Cette situation, ça te parle ?</div>', unsafe_allow_html=True)
    with carte("quiz"):
        st.markdown(f'<p class="texte-carte-quiz">{echapper(texte)}</p>', unsafe_allow_html=True)
    col1, col2, col3 = st.columns(3)
    choix = None
    if col1.button("👍 Ça m'intéresse", use_container_width=True):
        choix = OUI
    if col2.button("👎 Pas pour moi", use_container_width=True):
        choix = NON
    if col3.button("⏭ Je ne sais pas", use_container_width=True):
        choix = PASSE
    if choix:
        reponses[id_carte] = choix
        st.rerun()
    st.divider()
    if st.button("📊 Voir mes résultats", type="primary", use_container_width=True):
        aller_a("resultat")
    if cartes_comptees(reponses) < SEUIL_FIABLE:
        st.caption(f"⚠️ {MESSAGE_PEU_FIABLE}.")
    else:
        st.caption("Tu peux t'arrêter quand tu veux, ou continuer pour affiner tes pistes.")
    st.caption("Cartes écrites par l'équipe à partir du modèle RIASEC (HYPOTHÈSE), pas un test validé.")


def liste_csv(valeur):
    """« a;b;c » → « a, b, c » ; vide → information non disponible."""
    elements = [v.strip() for v in str(valeur or "").split(";") if v.strip()]
    return ", ".join(elements) if elements else NON_DISPONIBLE


def afficher_domaine(rang, domaine, reponses, ajustement=None, pourcentage=None):
    ajustement = ajustement or {}
    with carte(f"domaine_{domaine['id']}"):
        gauche, droite = st.columns([1, 2], gap="large")
        with gauche:
            emoji = emoji_domaine(domaine)
            st.markdown(
                f'<span class="rang">{rang_texte(rang)}</span>'
                f'<div class="emoji-domaine">{emoji}</div>'
                f'<div class="grand-domaine">{domaine["nom"]}</div>'
                + (f'<div class="pourcentage-domaine">{pourcentage} %</div>'
                   f'<div class="pourcentage-legende">de compatibilité · HYPOTHÈSE</div>'
                   if pourcentage is not None else ""),
                unsafe_allow_html=True,
            )
        with droite:
            st.markdown("**Ce que c'est**")
            st.write(domaine["description"] or NON_DISPONIBLE)
            st.markdown(f"**Exemples de métiers :** {liste_csv(domaine['metiers'])}")
            st.markdown(f"**Types de formations :** {liste_csv(domaine.get('types_formations'))}")

            st.markdown('**Pourquoi ce domaine te correspond** <span class="badge-hypothese">HYPOTHÈSE</span>',
                        unsafe_allow_html=True)
            raisons = expliquer_domaine(domaine["id"], domaine["codes_riasec"], reponses, cartes())
            if raisons:
                st.markdown("Tu as aimé :")
            for texte in raisons:
                st.markdown(f"- 👍 {texte}")
            if ajustement.get("positifs"):
                mots = ", ".join(f"*{m}*" for m in ajustement["positifs"])
                st.markdown(f"- ✍️ Tu as écrit que tu aimais ou qu'il t'attirait : {mots}")
            if ajustement.get("negatifs"):
                mots = ", ".join(f"*{m}*" for m in ajustement["negatifs"])
                st.markdown(f"- ✍️ Tu as écrit ne pas vouloir : {mots} — on a baissé cette piste.")
            for texte in ajustement.get("raisons_profil", []):
                st.markdown(f"- 📝 {texte} (matières que tu aimes)")
            if not raisons and not ajustement.get("positifs") and not ajustement.get("raisons_profil"):
                st.markdown(f"- {NON_DISPONIBLE}")
            source = domaine.get("source_url") or A_COMPLETER
            st.caption(
                f"Domaine et métiers proposés par l'équipe ({domaine.get('etiquette') or 'HYPOTHÈSE'}) · "
                f"source : {source} · mis à jour le {domaine.get('date_info') or A_COMPLETER}"
            )
            if st.button("Voir les métiers de ce domaine →", key=f"metiers_{domaine['id']}"):
                st.session_state["domaine_choisi"] = domaine["id"]
                aller_a("metiers")


def ecran_resultat():
    st.session_state["quiz_fini"] = True
    pseudo = st.session_state["profil"].get("pseudo")
    reponses = st.session_state["reponses"]
    st.title(f"Tes pistes à explorer{', ' + pseudo if pseudo else ''}")
    st.info(MESSAGE_LIMITE)
    total = len(cartes())
    nb = sum(1 for id_carte in cartes()["id"] if id_carte in reponses)
    if cartes_comptees(reponses) < SEUIL_FIABLE:
        st.warning(f"{MESSAGE_PEU_FIABLE} ({nb} carte{'s' if nb > 1 else ''} sur {total}).")
    if nb < total and st.button(f"← Continuer à swiper ({nb} / {total})"):
        aller_a("quiz")
    profil = st.session_state["profil"]
    scores = calculer_scores(reponses, cartes())
    # Sans aucun 👍, les ⏭ (demi-réponses neutres) ne suffisent pas à proposer une piste.
    scores_classement = scores if OUI in reponses.values() else {}
    questionnaires = reponses_depuis(st.session_state)
    ajustements = ajustements_texte(
        [profil.get("texte_aime", ""), profil.get("texte_attire", "")],
        profil.get("texte_refuse", ""),
        mots_cles(),
    )
    for id_domaine, bonus in q_interets.bonus_domaines(questionnaires, table_bonus()).items():
        a = ajustements.setdefault(id_domaine, {"bonus": 0.0, "positifs": [], "negatifs": []})
        a["bonus"] += bonus["bonus"]
        a["raisons_profil"] = bonus["raisons"]
    if scores_classement:  # sans aucun 👍, pas de piste (même règle que le RIASEC)
        for id_domaine, bonus in bonus_cartes(reponses, cartes()).items():
            a = ajustements.setdefault(id_domaine, {"bonus": 0.0, "positifs": [], "negatifs": []})
            a["bonus"] += bonus
    classement = meilleurs_domaines(scores_classement, domaines(), n=len(domaines()), ajustements=ajustements)
    top, moyen = domaines_compatibles(classement)
    # Pour l'écran des métiers : % de chaque domaine affiché (HYPOTHÈSE).
    st.session_state["pourcentages_domaines"] = {d: int(p) for d, p in zip(top["id"], top["pourcentage"])}

    if top.empty:
        st.warning(
            "Tu n'as mis aucun 👍 : on n'a pas assez d'éléments pour te proposer des pistes. "
            "Recommence en gardant les situations qui t'attirent, même un peu."
        )
    elif moyen:
        st.warning(f"{MESSAGE_MOYEN}. Voici tes 3 meilleures pistes.")
    else:
        n = len(top)
        st.success(f"{n} domaine{'s' if n > 1 else ''} à {SEUIL_DOMAINE} % de compatibilité ou plus, "
                   "du plus haut au plus bas.")
    for rang, (_, domaine) in enumerate(top.iterrows(), start=1):
        afficher_domaine(rang, domaine, reponses, ajustements.get(domaine["id"]), int(domaine["pourcentage"]))

    with st.expander("Comment c'est calculé ?"):
        st.write(
            "Pour chaque type d'intérêt (modèle de Holland, RIASEC) : nombre de 👍 divisé par le nombre "
            f"de cartes répondues ; un ⏭ compte comme une demi-réponse neutre (+{POIDS_PASSE_VUES:g} carte, "
            f"+{POIDS_PASSE_OUI:g} 👍). Score d'un domaine : somme des scores des types "
            "de son code, le 1er type compte double, plus un petit bonus (au plus "
            f"+{BONUS_CARTES:g}) selon la part de 👍 sur les cartes rattachées à ce domaine. Si tu as répondu aux questions libres, un domaine "
            f"dont un mot-clé apparaît gagne +{BONUS_TEXTE:g} (ce que tu aimes ou ce qui t'attire) ou perd "
            f"{BONUS_TEXTE:g} (ce que tu ne veux pas faire). Les matières que tu aimes (quiz de départ) "
            f"ajoutent un petit bonus par domaine (au plus +{q_interets.BONUS_MAX:g}). "
            "Compatibilité en % : score du domaine divisé par le score maximal de son code RIASEC "
            f"(nombre de lettres + 1), borné à 100 %. On montre les domaines à {SEUIL_DOMAINE} % ou plus ; "
            "s'il n'y en a aucun, les 3 meilleurs. "
            "Méthode de l'équipe (HYPOTHÈSE), pas un test validé."
        )
        for t, nom in NOMS_TYPES.items():
            if t in scores:
                st.write(f"**{nom}** — {scores[t]:.0%}")
                st.progress(scores[t])
            else:
                st.write(f"**{nom}** — information non disponible (aucune carte de ce type)")
    if st.button("↺ Recommencer"):
        recommencer()


ECRANS = {
    "accueil": ecran_accueil, "presentation": ecran_presentation, "quiz": ecran_quiz,
    "resultat": ecran_resultat, "metiers": ecran_metiers, "fiche_metier": ecran_fiche_metier,
    "etablissements": ecran_formation, "opportunites": ecran_opportunites,
}

initialiser()
ecran = ANCIENS_NOMS.get(st.session_state["ecran"], st.session_state["ecran"])
if ecran not in ECRANS:  # ancien écran (ex. « affiner », « questionnaire ») → résultats
    ecran = "resultat"
st.session_state["ecran"] = ecran
if ecran != "accueil":
    afficher_barre_laterale()
ECRANS[st.session_state["ecran"]]()
