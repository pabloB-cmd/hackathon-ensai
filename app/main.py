"""Point d'entrée Streamlit — propriétaire : Pablo.

3 écrans pilotés par st.session_state["ecran"] : demarrage → quiz → resultat.
Aucune donnée personnelle conservée hors de la session du navigateur.
"""

import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from engine.profil import NOMS_TYPES, NON, OUI, PASSE, calculer_scores, charger_cartes  # noqa: E402

st.set_page_config(page_title="Chemins", page_icon="🧭")

MESSAGE_LIMITE = (
    "Ce sont des pistes, pas un verdict. Un quiz de 2 minutes ne mesure "
    "ni tes capacités ni ta personnalité."
)


@st.cache_data
def cartes():
    return charger_cartes()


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


def ecran_demarrage():
    st.title("🧭 Chemins")
    st.write("Découvre des domaines qui pourraient te plaire, et pourquoi. Aucun compte, aucun nom demandé.")
    with st.form("demarrage"):
        situation = st.radio(
            "Où en es-tu ?",
            [
                "Lycée — seconde", "Lycée — première", "Lycée — terminale",
                "Études sup — L1", "Études sup — L2-L3", "Études sup — BTS-BUT",
                "Études sup — prépa", "Études sup — école", "Études sup — master",
                "Je veux me réorienter",
            ],
        )
        filiere = st.selectbox(
            "Dans quelle filière ou spécialités ? (facultatif)",
            [
                "(je préfère ne pas répondre)", "Maths", "Physique-chimie", "SVT",
                "SES", "HGGSP", "HLP", "LLCER", "NSI", "Arts", "Bac techno", "Bac pro",
                "Licence / université", "Autre",
            ],
        )
        objectif = st.radio(
            "Ce que tu cherches",
            [
                "Choisir une première formation",
                "Changer de voie",
                "Trouver une spécialisation ou un double diplôme",
            ],
        )
        pseudo = st.text_input("Pseudonyme (facultatif, seulement pour l'affichage)", max_chars=30)
        if st.form_submit_button("C'est parti →", type="primary"):
            st.session_state["profil"] = {
                "situation": situation,
                "filiere": None if filiere.startswith("(") else filiere,
                "objectif": objectif,
                "pseudo": pseudo.strip() or None,
            }
            aller_a("quiz")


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
    st.caption("Cartes de démonstration — étiquette SIMULÉ.")


def ecran_resultat():
    pseudo = st.session_state["profil"].get("pseudo")
    st.title(f"Tes pistes{', ' + pseudo if pseudo else ''}")
    st.info(MESSAGE_LIMITE)
    scores = calculer_scores(st.session_state["reponses"], cartes())
    st.subheader("Scores par type d'intérêt (provisoire)")
    if not scores:
        st.write("Tu as passé toutes les cartes : information non disponible.")
    for t, nom in NOMS_TYPES.items():
        if t in scores:
            st.write(f"**{nom}** — {scores[t]:.0%}")
            st.progress(scores[t])
        else:
            st.write(f"**{nom}** — information non disponible (carte passée)")
    st.caption("Méthode : 👍 / cartes répondues par type, les ⏭ ne comptent pas. HYPOTHÈSE, pas un test validé.")
    if st.button("↺ Recommencer"):
        recommencer()


initialiser()
{"demarrage": ecran_demarrage, "quiz": ecran_quiz, "resultat": ecran_resultat}[st.session_state["ecran"]]()
