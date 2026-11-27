"""Point d'entrée Streamlit — propriétaire : Pablo.

Écrans pilotés par st.session_state["ecran"] (voir app/navigation.py) :
accueil → presentation → quiz → resultat → metiers → fiche_metier → etablissements,
plus, depuis la barre latérale (visible après l'accueil) : questionnaire et opportunites.
Aucune donnée personnelle conservée hors de la session du navigateur.
"""

import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.accueil import ecran_accueil  # noqa: E402
from app.barre_laterale import afficher_barre_laterale  # noqa: E402
from app.bientot import ecran_bientot  # noqa: E402
from app.navigation import ANCIENS_NOMS, aller_a  # noqa: E402
from app.opportunites import ecran_opportunites  # noqa: E402
from app.questionnaire import ecran_questionnaire, effacer_reponses_questionnaires  # noqa: E402
from app.style import EMOJIS_DOMAINES, appliquer_style  # noqa: E402
from engine.questionnaires import interets as q_interets, reponses_depuis  # noqa: E402
from engine.demarrage import (  # noqa: E402
    CHAMPS_PAGES, ETABLISSEMENT_PAGE, ETAPES_OBLIGATOIRES, MODES_APPRENTISSAGE,
    NB_ETAPES, OBJECTIFS, SERIE_PAGE, SERIES_TECHNO, SITUATION_AUTRE, SITUATIONS, SPECIALITES,
    SPECIALITES_PAGE, TITRES_ETAPES, TRANCHES_NIVEAU, TYPES_ETABLISSEMENT, VOIE_PRO_PAGE,
    contenu_page_3, demande_specialites_terminale, etape_precedente, etape_suivante,
    nettoyer_profil, serie_techno, type_etablissement_probable, valider_specialites,
)
from engine.profil import (  # noqa: E402
    BONUS_TEXTE, NOMS_TYPES, NON, OUI, PASSE, ajustements_texte, calculer_scores,
    charger_cartes, charger_domaines, charger_mots_cles, expliquer_domaine,
    meilleurs_domaines, rang_texte,
)

st.set_page_config(page_title="Chemins", page_icon="🧭", layout="wide")
appliquer_style()

NON_DISPONIBLE = "information non disponible"

MESSAGE_LIMITE = (
    "Ce sont des pistes, pas un verdict. Un quiz de 2 minutes ne mesure "
    "ni tes capacités ni ta personnalité."
)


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


MESSAGE_CONFIDENTIALITE = (
    "Tes réponses restent sur ton appareil (dans la session du navigateur) : aucun compte, "
    "rien n'est envoyé ailleurs."
)


def initialiser():
    st.session_state.setdefault("ecran", "accueil")
    st.session_state.setdefault("etape", 1)
    st.session_state.setdefault("profil", {})
    st.session_state.setdefault("reponses", {})
    st.session_state.setdefault("index_carte", 0)
    st.session_state.setdefault("affiner", {})


def aller_etape(etape):
    st.session_state["etape"] = etape
    st.rerun()


def recommencer():
    for cle in ["ecran", "ecran_precedent", "quiz_fini", "domaine_choisi", "etape", "profil", "reponses", "index_carte", "affiner"]:
        st.session_state.pop(cle, None)
    effacer_reponses_questionnaires()
    st.rerun()


# --- Widgets qui gardent leur valeur d'une page à l'autre ---------------------------------
# Streamlit efface la valeur d'un widget qui n'est plus affiché. On garde donc chaque réponse
# dans un dictionnaire (profil ou affiner) et on ré-initialise le widget depuis ce dictionnaire.

def champ(fonction, nom, label, defaut=None, stockage="profil", **kwargs):
    donnees = st.session_state[stockage]
    cle = f"w_{stockage}_{nom}"
    if cle not in st.session_state:
        valeur = donnees.get(nom)
        st.session_state[cle] = defaut if valeur is None else valeur
    valeur = fonction(label, key=cle, **kwargs)
    donnees[nom] = valeur
    return valeur


def cases_a_cocher(options, nom, nb_colonnes=2):
    """Cases à cocher en colonnes ; la liste des options cochées va dans profil[nom]."""
    profil = st.session_state["profil"]
    deja = profil.get(nom) or []
    colonnes = st.columns(nb_colonnes)
    coches = []
    for i, opt in enumerate(options):
        cle = f"w_profil_{nom}_{i}"
        if cle not in st.session_state:
            st.session_state[cle] = opt in deja
        if colonnes[i % nb_colonnes].checkbox(opt, key=cle):
            coches.append(opt)
    profil[nom] = coches
    return coches


# --- Démarrage en 6 pages ----------------------------------------------------------------

def page_pseudo():
    champ(st.text_input, "pseudo", "Pseudonyme (facultatif)", defaut="", max_chars=30,
          placeholder="ex. Étoile42")
    st.caption("Pas ton nom ni ton prénom : un pseudo sert seulement à personnaliser l'affichage.")
    return True


def page_formation():
    profil = st.session_state["profil"]
    avant = profil.get("situation")
    situation = champ(
        st.selectbox, "situation", "Où en es-tu ?", options=list(SITUATIONS),
        placeholder="Tape pour chercher (ex. Terminale, STMG, L1 Droit, BUT)…",
    )
    if situation != avant:  # la page 3 dépend de ce choix : on repart de zéro
        for nom in CHAMPS_PAGES[3]:
            profil.pop(nom, None)
    if situation == SITUATION_AUTRE:
        champ(st.text_input, "situation_autre", "Décris ta situation en quelques mots (facultatif)",
              defaut="", max_chars=100)
    if situation is None:
        st.caption("C'est la seule question obligatoire.")
    return situation is not None


def page_precisions():
    situation = st.session_state["profil"].get("situation")
    contenu = contenu_page_3(situation)
    if contenu == SPECIALITES_PAGE:
        premiere = champ(st.multiselect, "specialites_premiere", "Tes 3 spécialités de première",
                         defaut=[], options=SPECIALITES, max_selections=3)
        terminale = None
        if demande_specialites_terminale(situation):
            # ne garder que des spécialités encore choisies en 1re (sinon Streamlit refuse la valeur)
            profil = st.session_state["profil"]
            profil["specialites_terminale"] = [s for s in profil.get("specialites_terminale") or []
                                               if s in premiere]
            cle = "w_profil_specialites_terminale"
            if cle in st.session_state:
                st.session_state[cle] = [s for s in st.session_state[cle] if s in premiere]
            terminale = champ(st.multiselect, "specialites_terminale", "Les 2 que tu as gardées en terminale",
                              defaut=[], options=premiere, max_selections=2, disabled=not premiere)
            terminale = [s for s in terminale if s in premiere]
            st.session_state["profil"]["specialites_terminale"] = terminale
        for message in valider_specialites(premiere, terminale or None):
            st.warning(message)
    elif contenu == SERIE_PAGE:
        champ(st.selectbox, "serie", "Ta série", defaut=serie_techno(situation), options=SERIES_TECHNO)
    elif contenu == VOIE_PRO_PAGE:
        champ(st.text_input, "domaine_pro", "Ton domaine ou ta spécialité (ex. commerce, électricité, cuisine…)",
              defaut="", max_chars=100)
    elif contenu == ETABLISSEMENT_PAGE:
        champ(st.radio, "type_etablissement", "Type d'établissement",
              defaut=type_etablissement_probable(situation), options=TYPES_ETABLISSEMENT)
        champ(st.text_input, "nom_etablissement", "Nom de l'établissement (facultatif)",
              defaut="", max_chars=100)
    return True


def page_niveau():
    champ(st.radio, "niveau", "Ta moyenne générale, à peu près (facultatif)", options=TRANCHES_NIVEAU)
    with st.container(border=True):
        st.markdown("**À quoi ça sert ?**")
        st.write(
            "Ça ne change pas les domaines proposés et n'exclut aucune formation. Ça servira seulement, "
            "dans l'explorateur, à repérer les formations très sélectives pour que tu puisses équilibrer "
            "tes choix. On ne demande jamais de note exacte, et ta réponse reste sur ton appareil."
        )
    return True


def page_envies():
    champ(st.text_area, "texte_aime", "Tes passions, tes activités en dehors des cours", defaut="",
          max_chars=300, placeholder="ex. je fais du foot, je code des petits jeux, je dessine…")
    champ(st.radio, "mode_apprentissage", "Tu apprends mieux…", options=MODES_APPRENTISSAGE, horizontal=True)
    champ(st.text_area, "texte_attire", "Tes ambitions : un métier ou un domaine qui t'attire, même vaguement",
          defaut="", max_chars=300)
    champ(st.text_area, "texte_refuse", "Ce que tu ne veux surtout pas faire", defaut="", max_chars=300)
    st.caption("Tout est facultatif. On cherche simplement des mots-clés de domaines dans tes réponses.")
    return True


def page_objectifs():
    st.markdown("**Ce que tu cherches** (facultatif, plusieurs choix possibles)")
    cases_a_cocher(OBJECTIFS, "objectifs")
    return True


PAGES = {
    1: page_pseudo, 2: page_formation, 3: page_precisions,
    4: page_niveau, 5: page_envies, 6: page_objectifs,
}


def lancer_quiz():
    st.session_state["profil"] = nettoyer_profil(st.session_state["profil"])
    aller_a("quiz")


def ecran_presentation():
    etape = st.session_state["etape"]
    profil = st.session_state["profil"]
    st.title("🧭 Faisons connaissance")
    st.progress(etape / NB_ETAPES, text=f"Étape {etape} / {NB_ETAPES} — {TITRES_ETAPES[etape]}")

    peut_continuer = PAGES[etape]()
    situation = profil.get("situation")

    st.divider()
    col_retour, col_passer, col_suivant = st.columns(3)
    if etape == 1 and col_retour.button("← Accueil", use_container_width=True):
        aller_a("accueil")
    if etape > 1 and col_retour.button("← Retour", use_container_width=True):
        aller_etape(etape_precedente(etape, situation))
    if etape not in ETAPES_OBLIGATOIRES and col_passer.button("Passer", use_container_width=True):
        for nom in CHAMPS_PAGES[etape]:
            profil.pop(nom, None)
        if etape == NB_ETAPES:
            lancer_quiz()
        aller_etape(etape_suivante(etape, situation))
    if etape < NB_ETAPES:
        if col_suivant.button("Suivant →", type="primary", use_container_width=True,
                              disabled=not peut_continuer):
            aller_etape(etape_suivante(etape, situation))
    elif col_suivant.button("Lancer le quiz →", type="primary", use_container_width=True):
        lancer_quiz()
    st.caption(MESSAGE_CONFIDENTIALITE)


def ecran_quiz():
    df = cartes()
    i = st.session_state["index_carte"]
    if i >= len(df):
        st.session_state["quiz_fini"] = True
        aller_a("resultat")
        return
    carte = df.iloc[i]
    st.progress(i / len(df), text=f"Carte {i + 1} / {len(df)}")
    st.subheader("Cette situation, ça te parle ?")
    with st.container(border=True):
        st.markdown(f"### {carte['texte']}")
    col1, col2, col3 = st.columns(3)
    choix = None
    if col1.button("👍 Ça m'intéresse", use_container_width=True):
        choix = OUI
    if col2.button("👎 Pas pour moi", use_container_width=True):
        choix = NON
    if col3.button("⏭ Je ne sais pas", use_container_width=True):
        choix = PASSE
    if choix:
        st.session_state["reponses"][carte["id"]] = choix
        st.session_state["index_carte"] = i + 1
        st.rerun()
    st.caption("Cartes écrites par l'équipe à partir du modèle RIASEC (HYPOTHÈSE), pas un test validé.")


def liste_csv(valeur):
    """« a;b;c » → « a, b, c » ; vide → information non disponible."""
    elements = [v.strip() for v in str(valeur or "").split(";") if v.strip()]
    return ", ".join(elements) if elements else NON_DISPONIBLE


def afficher_domaine(rang, domaine, reponses, ajustement=None):
    ajustement = ajustement or {}
    with st.container(border=True):
        gauche, droite = st.columns([1, 2], gap="large")
        with gauche:
            emoji = EMOJIS_DOMAINES.get(domaine["id"], "🧭")
            st.markdown(
                f'<span class="rang">{rang_texte(rang)}</span>'
                f'<div class="emoji-domaine">{emoji}</div>'
                f'<div class="grand-domaine">{domaine["nom"]}</div>',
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
                st.markdown(f"- 📝 {texte} (questionnaire « Intérêts et passions »)")
            if not raisons and not ajustement.get("positifs") and not ajustement.get("raisons_profil"):
                st.markdown(f"- {NON_DISPONIBLE}")
            source = domaine["source_url"] or NON_DISPONIBLE
            st.caption(
                f"Domaine et métiers proposés par l'équipe ({domaine.get('etiquette') or 'HYPOTHÈSE'}) · "
                f"source : {source} · mis à jour le {domaine['date_info'] or NON_DISPONIBLE}"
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
    profil = st.session_state["profil"]
    scores = calculer_scores(reponses, cartes())
    questionnaires = reponses_depuis(st.session_state)
    ajustements = ajustements_texte(
        [profil.get("texte_aime", ""), profil.get("texte_attire", ""),
         questionnaires.get("interets_sujets") or "", questionnaires.get("interets_progres") or ""],
        profil.get("texte_refuse", ""),
        mots_cles(),
    )
    for id_domaine, bonus in q_interets.bonus_domaines(questionnaires, table_bonus()).items():
        a = ajustements.setdefault(id_domaine, {"bonus": 0.0, "positifs": [], "negatifs": []})
        a["bonus"] += bonus["bonus"]
        a["raisons_profil"] = bonus["raisons"]
    top = meilleurs_domaines(scores, domaines(), n=3, ajustements=ajustements)

    if top.empty:
        st.warning(
            "Tu n'as mis aucun 👍 : on n'a pas assez d'éléments pour te proposer des pistes. "
            "Recommence en gardant les situations qui t'attirent, même un peu."
        )
    for rang, (_, domaine) in enumerate(top.iterrows(), start=1):
        afficher_domaine(rang, domaine, reponses, ajustements.get(domaine["id"]))

    with st.expander("Comment c'est calculé ?"):
        st.write(
            "Pour chaque type d'intérêt (modèle de Holland, RIASEC) : nombre de 👍 divisé par le nombre "
            "de cartes répondues, les ⏭ ne comptent pas. Score d'un domaine : somme des scores des types "
            "de son code, le 1er type compte double. Si tu as répondu aux questions libres, un domaine "
            f"dont un mot-clé apparaît gagne +{BONUS_TEXTE:g} (ce que tu aimes ou ce qui t'attire) ou perd "
            f"{BONUS_TEXTE:g} (ce que tu ne veux pas faire). Le questionnaire « Intérêts et passions » ajoute "
            f"un petit bonus par domaine (au plus +{q_interets.BONUS_MAX:g}) : une matière aimée et réussie "
            "compte double. Méthode de l'équipe (HYPOTHÈSE), pas un test validé."
        )
        for t, nom in NOMS_TYPES.items():
            if t in scores:
                st.write(f"**{nom}** — {scores[t]:.0%}")
                st.progress(scores[t])
            else:
                st.write(f"**{nom}** — information non disponible (cartes passées)")
    with st.container(border=True):
        st.markdown("**Affiner mes pistes** (facultatif)")
        st.caption("5 questionnaires courts dans le menu à gauche : intérêts, lieu de vie, ressources, "
                   "façon d'apprendre, ambitions. Ils précisent tes pistes et débloquent « Mes opportunités ». "
                   "Tout reste sur ton appareil.")

    if st.button("↺ Recommencer"):
        recommencer()


ECRANS = {
    "accueil": ecran_accueil, "presentation": ecran_presentation, "quiz": ecran_quiz,
    "resultat": ecran_resultat, "metiers": ecran_bientot, "fiche_metier": ecran_bientot,
    "etablissements": ecran_bientot,
    "questionnaire": ecran_questionnaire, "opportunites": ecran_opportunites,
}

initialiser()
ecran = ANCIENS_NOMS.get(st.session_state["ecran"], st.session_state["ecran"])
if ecran not in ECRANS:  # ancien écran (ex. « affiner ») → résultats
    ecran = "resultat"
st.session_state["ecran"] = ecran
if ecran != "accueil":
    afficher_barre_laterale()
ECRANS[st.session_state["ecran"]]()
