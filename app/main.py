"""Point d'entrée Streamlit — propriétaire : Pablo.

Écrans pilotés par st.session_state["ecran"] (voir app/navigation.py) :
accueil → presentation → quiz → resultat → metiers → fiche_metier → etablissements,
plus, depuis la barre latérale (visible après l'accueil) : questionnaire et opportunites.
Aucune donnée personnelle conservée hors de la session du navigateur.
"""

import random
import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.accueil import ecran_accueil  # noqa: E402
from app.barre_laterale import afficher_barre_laterale, menu_verrouille  # noqa: E402
from app.navigation import ANCIENS_NOMS, aller_a  # noqa: E402
from app.opportunites import ecran_opportunites  # noqa: E402
from app.parcours import ecran_fiche_metier, ecran_formation, ecran_metiers  # noqa: E402
from app.precisions import (  # noqa: E402
    afficher_precision_situation, afficher_precisions_diplomes, effacer_precisions, finaliser_precisions,
    oublier_precisions,
)
from app.questionnaire import ecran_questionnaire, effacer_reponses_questionnaires  # noqa: E402
from app.style import appliquer_style, carte, echapper, emoji_domaine  # noqa: E402
from app.swipe import carte_swipe, enregistrer_reponse  # noqa: E402
from engine.colonnes import A_COMPLETER  # noqa: E402
from engine.questionnaires import interets as q_interets, reponses_depuis  # noqa: E402
from engine.demarrage import (  # noqa: E402
    AGE, AGES, AUCUN_DIPLOME, CHAMPS_ETAPES, DIPLOMES, ETAPES_OBLIGATOIRES, OBJECTIF, OBJECTIFS, PSEUDO, PSEUDO_MAX,
    SITUATION, SPECIALITES, SPECIALITES_ETAPE, TITRES_ETAPES, charger_diplomes, charger_situations,
    etape_precedente, etape_suivante, etapes, nb_specialites_max, nettoyer_profil, numero_etape,
    message_etape, reponse_valide, situations_par_categorie, valider_pseudo,
)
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
    "Ce sont des pistes, pas un verdict. Un quiz de 2 minutes ne mesure "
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


@st.cache_data
def ref_situations():
    return charger_situations()


@st.cache_data
def ref_diplomes():
    return charger_diplomes()


MESSAGE_CONFIDENTIALITE = (
    "Tes réponses restent sur ton appareil (dans la session du navigateur) : aucun compte, "
    "rien n'est envoyé ailleurs."
)


def initialiser():
    st.session_state.setdefault("ecran", "accueil")
    st.session_state.setdefault("etape", PSEUDO)
    st.session_state.setdefault("profil", {})
    st.session_state.setdefault("reponses", {})
    st.session_state.setdefault("index_carte", 0)
    st.session_state.setdefault("affiner", {})


def recommencer():
    for cle in ["ecran", "ecran_precedent", "quiz_fini", "domaine_choisi", "etape", "profil", "reponses",
                "index_carte", "affiner", "ordre_cartes", "presentation_finie",
                "metier_choisi", "formation_choisie"]:
        st.session_state.pop(cle, None)
    for cle in [c for c in st.session_state if c.startswith(("nb_metiers_", "nb_formations_"))]:
        del st.session_state[cle]
    effacer_reponses_questionnaires()
    effacer_precisions()
    st.rerun()


# --- Widgets qui gardent leur valeur d'une page à l'autre ---------------------------------
# Streamlit efface la valeur d'un widget qui n'est plus affiché. On garde donc chaque réponse
# dans un dictionnaire (profil ou affiner) et on ré-initialise le widget depuis ce dictionnaire.

def champ(fonction, nom, label, defaut=None, stockage="profil", cle=None, **kwargs):
    donnees = st.session_state[stockage]
    cle = cle or f"w_{stockage}_{nom}"
    if cle not in st.session_state:
        valeur = donnees.get(nom)
        st.session_state[cle] = defaut if valeur is None else valeur
    valeur = fonction(label, key=cle, **kwargs)
    donnees[nom] = valeur
    return valeur


def oublier(*noms):
    """Retire des réponses du profil et l'état des widgets correspondants."""
    profil = st.session_state["profil"]
    for nom in noms:
        profil.pop(nom, None)
        prefixe = f"w_profil_{nom}"
        for cle in [c for c in st.session_state if c == prefixe or c.startswith(prefixe + "_")]:
            del st.session_state[cle]


SOURCE_REFERENTIELS = ("Listes officielles (RÉEL, nomenclatures du ministère de l'Éducation nationale "
                       "et de l'Enseignement supérieur, à vérifier).")


# --- Quiz de présentation : une question par écran, toutes facultatives ----------------------

def page_pseudo():
    pseudo = champ(st.text_input, "pseudo", "Pseudonyme", defaut="",
                   max_chars=PSEUDO_MAX, placeholder="ex. Etoile42")
    st.caption(f"Pas ton nom ni ton prénom : {PSEUDO_MAX} caractères au maximum, lettres et chiffres "
               "seulement. Il sert juste à personnaliser l'affichage.")
    erreur = valider_pseudo(pseudo) if (pseudo or "").strip() else None
    if erreur:
        st.error(erreur)
    return reponse_valide(PSEUDO, st.session_state["profil"])


def page_age():
    champ(st.selectbox, "age", "Ton âge", options=AGES, index=None, placeholder="Choisis ton âge")
    return reponse_valide(AGE, st.session_state["profil"])


def page_situation():
    profil = st.session_state["profil"]
    par_categorie = situations_par_categorie(ref_situations())
    avant = profil.get("categorie")
    categorie = champ(st.selectbox, "categorie", "Ta situation actuelle", options=list(par_categorie),
                      index=None, placeholder="Choisis d'abord une catégorie…")
    if categorie != avant:  # nouvelle catégorie : la situation précise et les spécialités repartent de zéro
        oublier("situation", "specialites")
    if categorie:
        options = par_categorie[categorie]
        if len(options) == 1:
            profil["situation"] = options[0]
        else:
            avant_situation = profil.get("situation")
            situation = champ(st.selectbox, "situation", "Précise", options=options,
                              cle=f"w_profil_situation_{categorie}", index=None,
                              placeholder="Choisis dans la liste…")
            if situation != avant_situation:
                oublier("specialites")
    st.caption(SOURCE_REFERENTIELS)
    precision_ok = afficher_precision_situation(profil.get("situation"))
    return reponse_valide(SITUATION, profil) and precision_ok


def page_specialites():
    situation = st.session_state["profil"].get("situation")
    nb = nb_specialites_max(situation)
    champ(st.multiselect, "specialites", f"Tes spécialités ({nb} au maximum)", defaut=[],
          options=SPECIALITES, max_selections=nb, placeholder="Choisis dans la liste…")
    st.caption("Liste officielle des 13 spécialités de la voie générale.")
    return reponse_valide(SPECIALITES_ETAPE, st.session_state["profil"])


def page_diplomes():
    diplomes = champ(st.multiselect, "diplomes", "Les diplômes que tu as déjà obtenus", defaut=[],
                     options=list(ref_diplomes()["libelle"]), placeholder="Choisis dans la liste…")
    if AUCUN_DIPLOME in diplomes and len(diplomes) > 1:
        st.warning(f"« {AUCUN_DIPLOME} » ne va pas avec un autre diplôme : on gardera les autres.")
    st.caption("Plusieurs choix possibles. " + SOURCE_REFERENTIELS)
    precisions_ok = afficher_precisions_diplomes(diplomes)
    return reponse_valide(DIPLOMES, st.session_state["profil"]) and precisions_ok


def page_objectif():
    """Choix unique en 2 colonnes (st.radio ne se répartit pas en colonnes) : un bouton par proposition.

    Même clé (profil["objectif"]) et mêmes valeurs qu'avant ; la proposition choisie est en couleur.
    """
    profil = st.session_state["profil"]
    st.markdown('<p class="question-objectif">Ce que tu cherches</p>', unsafe_allow_html=True)
    moitie = (len(OBJECTIFS) + 1) // 2
    with st.container(key="choix_objectif"):
        for colonne, options in zip(st.columns(2, gap="large"), [OBJECTIFS[:moitie], OBJECTIFS[moitie:]]):
            for option in options:
                choisi = profil.get("objectif") == option
                if colonne.button(option, key=f"objectif_{OBJECTIFS.index(option)}", use_container_width=True,
                                  type="primary" if choisi else "secondary",
                                  icon=":material/check_circle:" if choisi else None):
                    profil["objectif"] = option
                    st.rerun()
    return reponse_valide(OBJECTIF, profil)


PAGES = {
    PSEUDO: page_pseudo, AGE: page_age, SITUATION: page_situation,
    SPECIALITES_ETAPE: page_specialites, DIPLOMES: page_diplomes, OBJECTIF: page_objectif,
}


def lancer_quiz():
    st.session_state["profil"] = nettoyer_profil(st.session_state["profil"], ref_situations(), ref_diplomes())
    finaliser_precisions(st.session_state["profil"])
    st.session_state["presentation_finie"] = True
    aller_a("quiz")


def aller_etape(etape):
    """Étape suivante/précédente ; None → fin (quiz de cartes) ou début (accueil)."""
    st.session_state["etape"] = etape
    st.rerun()


def ecran_presentation():
    profil = st.session_state["profil"]
    situation = profil.get("situation")
    etape = st.session_state["etape"]
    if etape not in etapes(situation):  # ancienne valeur (ex. numéro) → première question
        etape = st.session_state["etape"] = PSEUDO
    numero, total = numero_etape(etape, situation)
    st.title("🧭 Quiz de présentation")
    st.progress(numero / total, text=f"Question {numero} / {total} — {TITRES_ETAPES[etape]}")

    with carte("etape"):
        peut_continuer = PAGES[etape]()
    situation = profil.get("situation")  # a pu changer sur cette page

    st.divider()
    col_retour, col_passer, col_suivant = st.columns(3)
    if col_retour.button("← Précédent", use_container_width=True):
        precedente = etape_precedente(etape, situation)
        if precedente is None:
            aller_a("accueil")
        aller_etape(precedente)
    suivante = etape_suivante(etape, situation)
    if etape not in ETAPES_OBLIGATOIRES and col_passer.button("Passer", use_container_width=True):
        oublier(*CHAMPS_ETAPES[etape])
        oublier_precisions(etape)
        suivante = etape_suivante(etape, profil.get("situation"))
        if suivante is None:
            lancer_quiz()
        aller_etape(suivante)
    libelle = "Suivant →" if suivante else "Lancer le quiz →"
    if col_suivant.button(libelle, type="primary", use_container_width=True, disabled=not peut_continuer):
        if suivante is None:
            lancer_quiz()
        aller_etape(suivante)
    if not peut_continuer:
        st.info(message_etape(etape, profil))
    st.caption(MESSAGE_CONFIDENTIALITE)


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
    # Carte à swiper (composant maison, app/swipe.py) : → oui, ← non, flèches du clavier.
    choix = carte_swipe(id_carte, texte)
    # Carte de secours (texte seul) : masquée par la CSS dès que le composant swipe est chargé.
    with carte("quiz"):
        st.markdown(f'<p class="texte-carte-quiz">{echapper(texte)}</p>', unsafe_allow_html=True)
    # Boutons : toujours utilisables, même si le composant ne se charge pas.
    with st.container(key="boutons_swipe"):
        col_non, col_oui = st.columns(2)
        if col_non.button("👎 Pas pour moi", key="swipe_non", use_container_width=True):
            choix = NON
        if col_oui.button("👍 Ça m'intéresse", key="swipe_oui", use_container_width=True):
            choix = OUI
        if st.button("⏭ Je ne sais pas", key="swipe_passe", type="tertiary"):
            choix = PASSE
    if choix and enregistrer_reponse(reponses, id_carte, choix):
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


def afficher_domaine(rang, domaine, reponses, ajustement=None):
    ajustement = ajustement or {}
    with carte(f"domaine_{domaine['id']}"):
        gauche, droite = st.columns([1, 2], gap="large")
        with gauche:
            emoji = emoji_domaine(domaine)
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
        [profil.get("texte_aime", ""), profil.get("texte_attire", ""),
         questionnaires.get("interets_sujets") or "", questionnaires.get("interets_progres") or ""],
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
    top =meilleurs_domaines(scores_classement, domaines(), n=3, ajustements=ajustements)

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
            f"de cartes répondues ; un ⏭ compte comme une demi-réponse neutre (+{POIDS_PASSE_VUES:g} carte, "
            f"+{POIDS_PASSE_OUI:g} 👍). Score d'un domaine : somme des scores des types "
            "de son code, le 1er type compte double, plus un petit bonus (au plus "
            f"+{BONUS_CARTES:g}) selon la part de 👍 sur les cartes rattachées à ce domaine. Si tu as répondu aux questions libres, un domaine "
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
                st.write(f"**{nom}** — information non disponible (aucune carte de ce type)")
    with carte("affiner"):
        st.markdown("**Affiner mes pistes** (facultatif)")
        st.caption("5 questionnaires courts dans le menu à gauche : intérêts, lieu de vie, ressources, "
                   "façon d'apprendre, ambitions. Ils précisent tes pistes et débloquent « Mes opportunités ». "
                   "Tout reste sur ton appareil.")

    if st.button("↺ Recommencer"):
        recommencer()


ECRANS = {
    "accueil": ecran_accueil, "presentation": ecran_presentation, "quiz": ecran_quiz,
    "resultat": ecran_resultat, "metiers": ecran_metiers, "fiche_metier": ecran_fiche_metier,
    "etablissements": ecran_formation,
    "questionnaire": ecran_questionnaire, "opportunites": ecran_opportunites,
}

initialiser()
ecran = ANCIENS_NOMS.get(st.session_state["ecran"], st.session_state["ecran"])
if ecran not in ECRANS:  # ancien écran (ex. « affiner ») → résultats
    ecran = "resultat"
if ecran in ("questionnaire", "opportunites") and menu_verrouille():  # menu 🔒 → retour aux pistes
    ecran = "resultat"
st.session_state["ecran"] = ecran
if ecran != "accueil":
    afficher_barre_laterale()
ECRANS[st.session_state["ecran"]]()
