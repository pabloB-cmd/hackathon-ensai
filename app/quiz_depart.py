"""Quiz de départ : 15 questions, une par écran, avant le swipe — propriétaire : Pablo.

Remplace l'ancien « quiz de présentation » + l'ancien « QCM général » (écran séparé supprimé).
Logique et listes : engine/demarrage.py (questions 1 à 5) et engine/questionnaires/general.py (6 à 15).
Design (style appli mobile) : grandes cartes arrondies avec emoji, chips cliquables pour les listes,
état sélectionné bien visible, apparition douce (CSS dans app/style.py, design de Charles généralisé).
Clés de session inchangées : réponses 1 à 5 dans st.session_state["profil"], 6 à 15 dans
st.session_state[<clé>]. Ce sont des préférences déclarées, pas un test psychologique.
"""

import streamlit as st

from app.navigation import aller_a
from app.precisions import afficher_precision_situation, afficher_precisions_diplomes, finaliser_precisions
from app.style import carte, echapper
from engine.demarrage import (
    AGES, AUCUN_DIPLOME, DIPLOMES, ETAPES_OBLIGATOIRES, OBJECTIF, OBJECTIFS, PSEUDO, PSEUDO_MAX, SITUATION,
    SPECIALITES, SPECIALITES_ETAPE, TITRES_ETAPES, charger_diplomes, charger_situations, etape_precedente,
    etape_suivante, etapes, message_etape, nb_specialites_max, nettoyer_profil, numero_etape, reponse_valide,
    situations_par_categorie, valider_pseudo,
)
from engine.questionnaires import general, toutes_les_cles
from engine.questionnaires.commun import MULTI

PREFIXE_WIDGET = "w_q_"
MESSAGE_CONFIDENTIALITE = ("Tes réponses restent sur ton appareil (dans la session du navigateur) : aucun compte, "
                           "rien n'est envoyé ailleurs.")
SOURCE_REFERENTIELS = ("Listes officielles (RÉEL, nomenclatures du ministère de l'Éducation nationale "
                       "et de l'Enseignement supérieur, à vérifier).")

# Présentation seulement.
EMOJIS_ETAPES = {
    PSEUDO: "👋", SITUATION: "📍", DIPLOMES: "🎓", SPECIALITES_ETAPE: "🧪", OBJECTIF: "🧭",
    "interets_matieres_aimees": "❤️", "matieres_difficiles": "🧗", "perso_pratique_theorie": "🔧",
    "perso_encadrement": "🧑‍🏫", "perso_seul_groupe": "👥", "qualite_vie": "🌤️", "ambition_court_terme": "📅",
    "ambition_long_terme": "🔭", "remuneration_rapide": "⏱️", "famille_cout": "💶",
}
EMOJIS_CATEGORIES = {
    "Collège": "🏫", "Lycée général": "📚", "Lycée technologique": "🔬", "Lycée professionnel": "🛠️",
    "Études supérieures": "🎓", "Apprentissage": "💼", "En emploi": "👔", "Sans activité / en recherche": "🔎",
}
EMOJIS_OBJECTIFS = {"Première orientation": "🧭", "Me réorienter": "🔄", "Reprendre des études": "📚",
                    "Je ne sais pas encore": "🤷"}


@st.cache_data
def ref_situations():
    return charger_situations()


@st.cache_data
def ref_diplomes():
    return charger_diplomes()


def effacer_reponses_questionnaires():
    """Pour « Recommencer » : réponses 6 à 15, bloc Lieu et leurs widgets."""
    for cle in toutes_les_cles():
        st.session_state.pop(cle, None)
    for cle in [c for c in st.session_state if str(c).startswith((PREFIXE_WIDGET, "w_profil_", "choix_"))]:
        del st.session_state[cle]


# --- Briques d'interface ------------------------------------------------------------------------

def _emoji_et_texte(libelle: str) -> tuple:
    """« 🔧 En pratiquant » → (« 🔧 », « En pratiquant ») ; sans emoji → (None, libellé)."""
    tete, _, reste = libelle.partition(" ")
    return (tete, reste) if reste and not any(c.isalnum() for c in tete) else (None, libelle)


def titre_question(etape, texte, aide=None):
    st.markdown(
        f'<div class="question-emoji">{EMOJIS_ETAPES.get(etape, "✨")}</div>'
        f'<p class="question-titre">{echapper(texte)}</p>'
        + (f'<p class="question-aide">{echapper(aide)}</p>' if aide else ""),
        unsafe_allow_html=True,
    )


def cartes_choix(cle_groupe, options, choisi, libelle=lambda o: o, emoji=lambda o: None, colonnes=2):
    """Grandes cartes à choix unique (un bouton par option). Renvoie l'option cliquée, ou None."""
    # Options réparties par moitiés (1re moitié à gauche) : sur mobile, les colonnes s'empilent
    # et l'ordre reste celui de la liste (même principe que « Ce que tu cherches » de Charles).
    clique = None
    taille = -(-len(options) // colonnes)
    with st.container(key=f"choix_{cle_groupe}"):
        for n, col in enumerate(st.columns(colonnes, gap="medium")):
            for i in range(n * taille, min((n + 1) * taille, len(options))):
                option = options[i]
                texte = libelle(option)
                icone, texte = (emoji(option), texte) if emoji(option) else _emoji_et_texte(texte)
                if col.button(texte, key=f"choix_{cle_groupe}_{i}", icon=icone,
                              type="primary" if option == choisi else "secondary", use_container_width=True):
                    clique = option
    return clique


def _preremplir(cle_widget, valeur):
    if cle_widget not in st.session_state and valeur is not None:
        st.session_state[cle_widget] = valeur


def chips(cle_widget, label, options, valeur, multi=True, maximum=None, format_func=str):
    """Grille de « chips » cliquables (st.pills). Renvoie la sélection (liste si multi)."""
    if multi:
        _preremplir(cle_widget, [o for o in (valeur or []) if o in options])
    else:
        _preremplir(cle_widget, valeur if valeur in options else None)

    def limiter():
        choix = st.session_state.get(cle_widget) or []
        if maximum and multi and len(choix) > maximum:
            st.session_state[cle_widget] = choix[:maximum]
            st.session_state[f"{cle_widget}_trop"] = True

    with st.container(key=f"chips_{cle_widget}"):
        v = st.pills(label, options, key=cle_widget, selection_mode="multi" if multi else "single",
                     format_func=format_func, label_visibility="collapsed", on_change=limiter)
    if st.session_state.pop(f"{cle_widget}_trop", False):
        st.warning(f"{maximum} choix au maximum.")
    return list(v or []) if multi else v


# --- Questions 1 à 5 (profil) --------------------------------------------------------------------

def _profil():
    return st.session_state["profil"]


def oublier(*noms):
    """Retire des réponses du profil et l'état des widgets correspondants."""
    profil = _profil()
    for nom in noms:
        profil.pop(nom, None)
        prefixe = f"w_profil_{nom}"
        for cle in [c for c in st.session_state if c == prefixe or c.startswith(prefixe + "_")]:
            del st.session_state[cle]


def page_pseudo():
    profil = _profil()
    titre_question(PSEUDO, "Comment on t'appelle ?", "Un pseudo, pas ton nom ni ton prénom.")
    _preremplir("w_profil_pseudo", profil.get("pseudo") or "")
    pseudo = st.text_input("Pseudonyme", key="w_profil_pseudo", max_chars=PSEUDO_MAX, placeholder="ex. Etoile42")
    profil["pseudo"] = pseudo
    st.caption(f"{PSEUDO_MAX} caractères au maximum, lettres et chiffres seulement.")
    erreur = valider_pseudo(pseudo) if (pseudo or "").strip() else None
    if erreur:
        st.error(erreur)
    st.markdown('<p class="question-sous-titre">Ton âge</p>', unsafe_allow_html=True)
    profil["age"] = chips("w_profil_age", "Ton âge", AGES, profil.get("age"), multi=False)
    return True


def page_situation():
    profil = _profil()
    titre_question(SITUATION, "Où en es-tu aujourd'hui ?")
    par_categorie = situations_par_categorie(ref_situations())
    categories = list(par_categorie)
    clic = cartes_choix("categorie", categories, profil.get("categorie"),
                        emoji=lambda c: EMOJIS_CATEGORIES.get(c, "📌"))
    if clic and clic != profil.get("categorie"):  # nouvelle catégorie : la suite repart de zéro
        oublier("situation", "specialites")
        profil["categorie"] = clic
        st.rerun()
    categorie = profil.get("categorie")
    if categorie in par_categorie:
        options = par_categorie[categorie]
        if len(options) == 1:
            profil["situation"] = options[0]
        else:
            st.markdown('<p class="question-sous-titre">Précise</p>', unsafe_allow_html=True)
            avant = profil.get("situation")
            situation = chips(f"w_profil_situation_{categorie}", "Précise", options, avant, multi=False)
            profil["situation"] = situation
            if situation != avant:
                oublier("specialites")
    st.caption(SOURCE_REFERENTIELS)
    return afficher_precision_situation(profil.get("situation"))


def page_diplomes():
    profil = _profil()
    titre_question(DIPLOMES, "Quels diplômes as-tu déjà obtenus ?", "Plusieurs choix possibles.")
    diplomes = chips("w_profil_diplomes", "Tes diplômes", list(ref_diplomes()["libelle"]), profil.get("diplomes"))
    profil["diplomes"] = diplomes
    if AUCUN_DIPLOME in diplomes and len(diplomes) > 1:
        st.warning(f"« {AUCUN_DIPLOME} » ne va pas avec un autre diplôme : on gardera les autres.")
    st.caption(SOURCE_REFERENTIELS)
    return afficher_precisions_diplomes(diplomes)


def page_specialites():
    profil = _profil()
    nb = nb_specialites_max(profil.get("situation"))
    titre_question(SPECIALITES_ETAPE, "Quelles sont tes spécialités ?", f"{nb} au maximum.")
    profil["specialites"] = chips("w_profil_specialites", f"Tes spécialités ({nb} au maximum)", SPECIALITES,
                                  profil.get("specialites"), maximum=nb)
    st.caption("Liste officielle des 13 spécialités de la voie générale.")
    return True


def page_objectif():
    """Choix unique en 2 colonnes de grandes cartes (design de Charles) : même clé profil["objectif"]."""
    profil = _profil()
    titre_question(OBJECTIF, "Ce que tu cherches")
    clic = cartes_choix("objectif", OBJECTIFS, profil.get("objectif"), emoji=EMOJIS_OBJECTIFS.get)
    if clic:
        profil["objectif"] = clic
        st.rerun()
    return True


PAGES_PROFIL = {PSEUDO: page_pseudo, SITUATION: page_situation, DIPLOMES: page_diplomes,
                SPECIALITES_ETAPE: page_specialites, OBJECTIF: page_objectif}


# --- Questions 6 à 15 (facultatives) -------------------------------------------------------------

def widget_question(q):
    """Une question de general.QUESTIONS (ou son complément) ; la réponse va dans st.session_state[clé]."""
    cle = q["cle"]
    enregistre = st.session_state.get(cle)
    if q["type"] == MULTI:
        v = chips(f"{PREFIXE_WIDGET}{cle}", q["texte"], q["options"], enregistre, maximum=q.get("max"),
                  format_func=lambda o: general.libelle(cle, o))
        st.session_state[cle] = v
        if q.get("max"):
            st.caption(f"{q['max']} choix au maximum.")
        else:
            st.caption("Plusieurs choix possibles.")
    else:
        clic = cartes_choix(cle, q["options"], enregistre, libelle=lambda o: general.libelle(cle, o))
        if clic:
            st.session_state[cle] = clic
            st.rerun()


def page_question(q):
    titre_question(q["cle"], q["texte"], q["pourquoi"])
    widget_question(q)
    if q.get("complement"):
        c = q["complement"]
        st.markdown(f'<p class="question-sous-titre">{echapper(c["texte"])}</p>', unsafe_allow_html=True)
        widget_question(c)
        st.caption(c["pourquoi"])
    return True


def passer_question(q):
    for c in [q] + ([q["complement"]] if q.get("complement") else []):
        st.session_state.pop(c["cle"], None)
        st.session_state.pop(f"{PREFIXE_WIDGET}{c['cle']}", None)


# --- Écran ---------------------------------------------------------------------------------------

def lancer_swipe():
    st.session_state["profil"] = nettoyer_profil(_profil(), ref_situations(), ref_diplomes())
    finaliser_precisions(st.session_state["profil"])
    st.session_state["presentation_finie"] = True
    aller_a("quiz")


def aller_etape(etape):
    st.session_state["etape"] = etape
    st.rerun()


def ecran_presentation():
    profil = _profil()
    etape = st.session_state.get("etape")
    if etape not in etapes(profil.get("situation")):  # ancienne valeur (ex. « age ») → première question
        etape = st.session_state["etape"] = PSEUDO
    numero, total = numero_etape(etape, profil.get("situation"))
    st.markdown('<div class="sur-titre">Quiz de départ</div>', unsafe_allow_html=True)
    st.progress(numero / total, text=f"{numero} / {total}")

    question = general.question_par_cle(etape)
    with carte(f"etape_{etape}"):
        if question:
            precisions_ok = page_question(question)
        else:
            precisions_ok = PAGES_PROFIL[etape]()
    situation = profil.get("situation")  # a pu changer sur cette page
    peut_continuer = reponse_valide(etape, profil) and precisions_ok

    col_retour, col_passer, col_suivant = st.columns(3)
    if col_retour.button("← Précédent", use_container_width=True):
        precedente = etape_precedente(etape, situation)
        if precedente is None:
            aller_a("accueil")
        aller_etape(precedente)
    suivante = etape_suivante(etape, situation)
    if etape not in ETAPES_OBLIGATOIRES and col_passer.button("Passer", use_container_width=True):
        passer_question(question)
        if suivante is None:
            lancer_swipe()
        aller_etape(suivante)
    libelle = "Continuer →" if suivante else "Lancer le swipe →"
    if col_suivant.button(libelle, type="primary", use_container_width=True, disabled=not peut_continuer,
                          key="continuer"):
        if suivante is None:
            lancer_swipe()
        aller_etape(suivante)
    if not peut_continuer:
        st.info(message_etape(etape, profil))
    st.caption(f"{TITRES_ETAPES.get(etape, '')} · " + (
        "Question facultative : tu peux passer. Ce n'est pas un test, juste tes préférences."
        if etape not in ETAPES_OBLIGATOIRES else MESSAGE_CONFIDENTIALITE))
