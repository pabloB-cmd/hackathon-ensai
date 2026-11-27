"""Point d'entrée Streamlit — propriétaire : Pablo.

3 écrans pilotés par st.session_state["ecran"] : demarrage → quiz → resultat.
Aucune donnée personnelle conservée hors de la session du navigateur.
"""

import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from engine.demarrage import (  # noqa: E402
    LYCEE_PRO, OBJECTIFS, SITUATION_AUTRE, SITUATIONS, SPECIALITES, categorie,
    demande_specialites, demande_specialites_terminale, valider_specialites,
)
from engine.profil import (  # noqa: E402
    BONUS_TEXTE, NOMS_TYPES, NON, OUI, PASSE, ajustements_texte, calculer_scores,
    charger_cartes, charger_domaines, charger_mots_cles, expliquer_domaine,
    meilleurs_domaines,
)

st.set_page_config(page_title="Chemins", page_icon="🧭")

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


def initialiser():
    st.session_state.setdefault("ecran", "demarrage")
    st.session_state.setdefault("profil", {})
    st.session_state.setdefault("reponses", {})
    st.session_state.setdefault("index_carte", 0)


def aller_a(ecran):
    st.session_state["ecran"] = ecran
    st.rerun()


def recommencer():
    for cle in ["ecran", "profil", "reponses", "index_carte"]:
        st.session_state.pop(cle, None)
    st.rerun()


def cases_a_cocher(options, prefixe, nb_colonnes=2):
    """Affiche des cases à cocher en colonnes, renvoie la liste des options cochées."""
    colonnes = st.columns(nb_colonnes)
    return [
        opt for i, opt in enumerate(options)
        if colonnes[i % nb_colonnes].checkbox(opt, key=f"{prefixe}_{i}")
    ]


def ecran_demarrage():
    st.title("🧭 Chemins")
    st.write("Découvre des domaines qui pourraient te plaire, et pourquoi. Aucun compte, aucun nom demandé.")

    situation = st.selectbox(
        "Où en es-tu ?",
        list(SITUATIONS),
        index=None,
        placeholder="Tape pour chercher (ex. STMG, L1 Droit, BUT)…",
    )
    cat = categorie(situation) if situation else None
    situation_autre = ""
    if situation == SITUATION_AUTRE:
        situation_autre = st.text_input("Précise ta situation (facultatif)", max_chars=100)

    spe_premiere, spe_terminale, domaine_pro = [], [], ""
    if situation and demande_specialites(situation):
        st.markdown("**Tes 3 spécialités de première** (facultatif)")
        spe_premiere = cases_a_cocher(SPECIALITES, "spe1")
        if demande_specialites_terminale(situation) and spe_premiere:
            st.markdown("**Les 2 que tu as gardées en terminale**")
            spe_terminale = cases_a_cocher(spe_premiere, "spe_term")
        terminale = spe_terminale if demande_specialites_terminale(situation) else None
        for message in valider_specialites(spe_premiere, terminale):
            st.warning(message)
    elif cat == LYCEE_PRO:
        domaine_pro = st.text_input(
            "Ton domaine ou ta spécialité (facultatif, ex. commerce, électricité, cuisine…)", max_chars=100
        )

    st.markdown("**Ce que tu cherches** (facultatif, plusieurs choix possibles)")
    objectifs = cases_a_cocher(OBJECTIFS, "objectif")

    with st.expander("✍️ 3 questions libres pour affiner (facultatif)"):
        texte_aime = st.text_area("Qu'est-ce que tu aimes faire en dehors des cours ?", max_chars=300)
        texte_attire = st.text_area("Un métier ou un domaine qui t'attire, même vaguement ?", max_chars=300)
        texte_refuse = st.text_area("Ce que tu ne veux surtout pas faire ?", max_chars=300)
        st.caption("On cherche simplement des mots-clés de domaines dans tes réponses. Rien n'est envoyé ailleurs.")

    pseudo = st.text_input("Pseudonyme (facultatif, seulement pour l'affichage)", max_chars=30)

    if st.button("C'est parti →", type="primary", disabled=situation is None):
        st.session_state["profil"] = {
            "situation": situation,
            "categorie": cat,
            "situation_autre": situation_autre.strip() or None,
            "specialites_premiere": spe_premiere,
            "specialites_terminale": spe_terminale,
            "domaine_pro": domaine_pro.strip() or None,
            "objectifs": objectifs,
            "texte_aime": texte_aime.strip(),
            "texte_attire": texte_attire.strip(),
            "texte_refuse": texte_refuse.strip(),
            "pseudo": pseudo.strip() or None,
        }
        aller_a("quiz")
    if situation is None:
        st.caption("Seule la première question est obligatoire.")


def ecran_quiz():
    df = cartes()
    i = st.session_state["index_carte"]
    if i >= len(df):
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


def afficher_domaine(rang, domaine, reponses, ajustement=None):
    ajustement = ajustement or {}
    with st.container(border=True):
        st.subheader(f"{rang}. {domaine['nom']}")
        st.write(domaine["description"] or "Description : information non disponible.")
        raisons = expliquer_domaine(domaine["id"], domaine["codes_riasec"], reponses, cartes())
        st.markdown("**Pourquoi cette piste ?**")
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
        if domaine["metiers"]:
            st.markdown("**Exemples de métiers :** " + ", ".join(domaine["metiers"].split(";")))
        source = domaine["source_url"] or "information non disponible"
        st.caption(
            f"Domaine et métiers proposés par l'équipe ({domaine.get('etiquette') or 'HYPOTHÈSE'}) · "
            f"source : {source} · mis à jour le {domaine['date_info'] or 'information non disponible'}"
        )


def ecran_resultat():
    pseudo = st.session_state["profil"].get("pseudo")
    reponses = st.session_state["reponses"]
    st.title(f"Tes pistes à explorer{', ' + pseudo if pseudo else ''}")
    st.info(MESSAGE_LIMITE)
    profil = st.session_state["profil"]
    scores = calculer_scores(reponses, cartes())
    ajustements = ajustements_texte(
        [profil.get("texte_aime", ""), profil.get("texte_attire", "")],
        profil.get("texte_refuse", ""),
        mots_cles(),
    )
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
            f"{BONUS_TEXTE:g} (ce que tu ne veux pas faire). Méthode de l'équipe (HYPOTHÈSE), pas un test validé."
        )
        for t, nom in NOMS_TYPES.items():
            if t in scores:
                st.write(f"**{nom}** — {scores[t]:.0%}")
                st.progress(scores[t])
            else:
                st.write(f"**{nom}** — information non disponible (cartes passées)")
    if st.button("↺ Recommencer"):
        recommencer()


initialiser()
{"demarrage": ecran_demarrage, "quiz": ecran_quiz, "resultat": ecran_resultat}[st.session_state["ecran"]]()
