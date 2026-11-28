"""QCM « Quelques questions sur toi » : toutes les questions obligatoires, questions 3, 4, 5 et 9 en
grandes cartes (app/obligatoire.py, app/choix_cartes.py, app/qcm.py)."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from app.obligatoire import MESSAGE_REPONSE, reponse_question_valide
from app.qcm import QUESTIONS_EN_CARTES
from engine.questionnaires import general, reponses_depuis
from engine.questionnaires.commun import CHOIX, MULTI

MAIN = str(Path(__file__).resolve().parent.parent / "app" / "main.py")
QUESTIONS = general.QUESTIONS
N = len(QUESTIONS)
LIBELLES_EN_CARTES = ["Tu apprends mieux…", "Tu préfères…", "Tu travailles mieux…",
                      "As-tu besoin de gagner ta vie rapidement ?"]


def qcm_a_la_question(index):
    at = AppTest.from_file(MAIN, default_timeout=60)
    at.session_state["ecran"] = "qcm"
    at.session_state["qcm_index"] = index
    return at.run()


def suivant(at):
    return next(b for b in at.button if b.label.startswith(("Suivant", "Lancer le swipe")))


def cartes(at, q):
    return [b for b in at.button if b.label in q["options"]]


def repondre(at, q):
    if q["type"] == MULTI:
        at.session_state[f"w_q_{q['cle']}"] = [q["options"][0]]
        at.run()
    else:
        next(b for b in cartes(at, q) if b.label == q["options"][0]).click().run()


def test_questions_en_cartes_reperees_par_libelle():
    assert [q["texte"] for q in QUESTIONS if q["cle"] in QUESTIONS_EN_CARTES] == LIBELLES_EN_CARTES
    assert [i + 1 for i, q in enumerate(QUESTIONS) if q["cle"] in QUESTIONS_EN_CARTES] == [3, 4, 5, 9]
    assert all(q["type"] == CHOIX for q in QUESTIONS if q["cle"] in QUESTIONS_EN_CARTES)


@pytest.mark.parametrize("index", range(N))
def test_chaque_question_est_obligatoire(index):
    q = QUESTIONS[index]
    at = qcm_a_la_question(index)
    assert not at.exception
    # sans réponse : bouton grisé, message dessous, aucun « Passer »
    assert suivant(at).disabled
    assert any(MESSAGE_REPONSE in i.value for i in at.info)
    assert not any("Passer" in b.label for b in at.button)
    assert not at.radio  # plus de liste à puces : rien n'est coché par défaut
    if q["type"] == CHOIX:
        assert len(cartes(at, q)) == len(q["options"])
        assert not any(b.proto.type == "primary" for b in cartes(at, q))
    # avec une réponse : on passe à la question suivante (ou au swipe)
    repondre(at, q)
    assert not suivant(at).disabled and not at.info
    suivant(at).click().run()
    assert not at.exception
    if index == N - 1:
        assert at.session_state["ecran"] == "quiz" and at.session_state["qcm_fini"]
    else:
        assert at.session_state["qcm_index"] == index + 1


@pytest.mark.parametrize("cle", sorted(QUESTIONS_EN_CARTES))
def test_carte_de_la_colonne_de_droite_enregistree(cle):
    index = next(i for i, q in enumerate(QUESTIONS) if q["cle"] == cle)
    q = QUESTIONS[index]
    at = qcm_a_la_question(index)
    colonnes = [c for c in at.columns if any(b.label in q["options"] for b in c.button)]
    assert len(colonnes) == 2  # 2 colonnes, comme « Ce que tu cherches »
    moitie = (len(q["options"]) + 1) // 2
    assert [b.label for b in colonnes[0].button] == q["options"][:moitie]
    assert [b.label for b in colonnes[1].button] == q["options"][moitie:]
    option = q["options"][moitie]  # 1re carte de la colonne de droite
    next(b for b in colonnes[1].button if b.label == option).click().run()
    assert at.session_state[cle] == option  # même clé, même valeur qu'avec st.radio
    assert [b.label for b in cartes(at, q) if b.proto.type == "primary"] == [option]  # état sélectionné
    assert not suivant(at).disabled
    # choix unique : un autre clic remplace le précédent
    next(b for b in cartes(at, q) if b.label == q["options"][0]).click().run()
    assert at.session_state[cle] == q["options"][0]
    assert [b.label for b in cartes(at, q) if b.proto.type == "primary"] == [q["options"][0]]


def test_reponse_retrouvee_apres_precedent():
    index = next(i for i, q in enumerate(QUESTIONS) if q["cle"] == "remuneration_rapide")
    at = qcm_a_la_question(index)
    next(b for b in at.button if b.label == general.REMU_ALTERNANCE).click().run()
    next(b for b in at.button if b.label.startswith("← Précédent")).click().run()
    assert at.session_state["qcm_index"] == index - 1
    at.session_state["qcm_index"] = index
    at.run()
    assert [b.label for b in cartes(at, QUESTIONS[index]) if b.proto.type == "primary"] == [general.REMU_ALTERNANCE]
    assert reponses_depuis(at.session_state)["famille_travailler"] == "Oui"  # score de Pablo inchangé


def test_autre_demande_un_texte():
    at = qcm_a_la_question(0)
    at.session_state["w_q_interets_matieres_aimees"] = ["Maths", "Autre"]
    at.run()
    champ = next(t for t in at.text_input if t.label == "Précise « Autre »")
    assert suivant(at).disabled and any(MESSAGE_REPONSE in i.value for i in at.info)
    champ.set_value("   ").run()
    assert suivant(at).disabled  # espaces seulement : pas une réponse
    next(t for t in at.text_input if t.label == "Précise « Autre »").set_value("Latin").run()
    assert not suivant(at).disabled
    suivant(at).click().run()
    assert at.session_state["qcm_index"] == 1
    assert at.session_state["interets_matieres_aimees"] == ["Maths", "Autre"]  # valeurs inchangées


def test_reponse_question_valide():
    choix = next(q for q in QUESTIONS if q["cle"] == "perso_encadrement")
    multi = QUESTIONS[0]
    assert not reponse_question_valide(choix, None)
    assert not reponse_question_valide(choix, "Inventée")
    assert reponse_question_valide(choix, choix["options"][1])
    assert not reponse_question_valide(multi, [])
    assert not reponse_question_valide(multi, ["Inventée"])
    assert reponse_question_valide(multi, ["Maths"])
    assert not reponse_question_valide(multi, ["Autre"], "  ")
    assert reponse_question_valide(multi, ["Autre"], "Latin")


def test_recommencer_efface_le_texte_autre():
    at = qcm_a_la_question(0)
    at.session_state["w_q_interets_matieres_aimees"] = ["Autre"]
    at.run()
    next(t for t in at.text_input if t.label == "Précise « Autre »").set_value("Latin").run()
    assert at.session_state["w_q_autre_interets_matieres_aimees"] == "Latin"
    at.session_state["ecran"] = "resultat"
    at.run()
    next(b for b in at.button if b.label == "↺ Recommencer").click().run()
    assert "w_q_autre_interets_matieres_aimees" not in at.session_state
