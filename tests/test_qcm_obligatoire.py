"""Questionnaire continu (présentation + QCM « Quelques questions sur toi ») : toutes les questions
obligatoires, toutes les questions à choix en grandes cartes, aucune phrase d'aide sous les questions
(app/questionnaire_continu.py, app/obligatoire.py, app/choix_cartes.py, app/qcm.py)."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from app.choix_cartes import LONGUEUR_UNE_COLONNE, nb_colonnes
from app.obligatoire import MESSAGE_REPONSE, reponse_question_valide
from app.qcm import QUESTIONS_EN_CARTES
from engine.demarrage import AGES, OBJECTIFS, SPECIALITES
from engine.questionnaires import general, reponses_depuis
from engine.questionnaires.commun import CHOIX, MULTI

MAIN = str(Path(__file__).resolve().parent.parent / "app" / "main.py")
QUESTIONS = general.QUESTIONS
N = len(QUESTIONS)
DEJA = 5  # questions de présentation avant le QCM (sans « Tes spécialités »)
LIBELLES_3_4_5_9 = ["Tu apprends mieux…", "Tu préfères…", "Tu travailles mieux…",
                    "As-tu besoin de gagner ta vie rapidement ?"]
PHRASES_SUPPRIMEES = ["Pourquoi on te demande ça", "Plusieurs choix possibles", "On ne demande jamais",
                      "Ce n'est pas un test", "Tes réponses restent sur ton appareil", "Listes officielles",
                      "Pas ton nom ni ton prénom"]


def qcm_a_la_question(index):
    at = AppTest.from_file(MAIN, default_timeout=60)
    at.session_state["ecran"] = "qcm"
    at.session_state["qcm_index"] = index
    return at.run()


def suivant(at):
    return next(b for b in at.button if b.label.startswith("Suivant"))


def cartes(at, q):
    return [b for b in at.button if b.label in q["options"]]


def choisir(at, texte):
    next(b for b in at.button if b.label == texte).click().run()


def colonnes_de(at, options):
    return [c for c in at.columns if any(b.label in options for b in c.button)]


def phrases_affichees(at):
    return " ".join(e.value for e in list(at.caption) + list(at.markdown))


def test_toutes_les_questions_du_qcm_en_cartes():
    assert QUESTIONS_EN_CARTES == {q["cle"] for q in QUESTIONS}
    assert [q["texte"] for q in QUESTIONS if q["type"] == CHOIX] == LIBELLES_3_4_5_9
    assert [i + 1 for i, q in enumerate(QUESTIONS) if q["type"] == CHOIX] == [3, 4, 5, 9]


def test_une_colonne_au_dela_de_45_caracteres():
    assert LONGUEUR_UNE_COLONNE == 45
    assert nb_colonnes(["a" * 45, "b"]) == 2 and nb_colonnes(["a" * 46, "b"]) == 1
    remu = next(q for q in QUESTIONS if q["cle"] == "remuneration_rapide")
    assert max(len(o) for o in remu["options"]) == 46 and nb_colonnes(remu["options"]) == 1
    assert nb_colonnes(OBJECTIFS) == 2 and nb_colonnes(AGES) == 2
    assert nb_colonnes(SPECIALITES) == 1  # mais imposées en 2 colonnes (choix de Charles)


@pytest.mark.parametrize("index", range(N))
def test_chaque_question_est_obligatoire(index):
    q = QUESTIONS[index]
    at = qcm_a_la_question(index)
    assert not at.exception
    # même questionnaire que la présentation : même titre, numérotation continue
    assert at.title[0].value == "🧭 Quiz de présentation"
    assert f"Question {DEJA + index + 1} / {DEJA + N}" in at.get("progress")[0].proto.text
    assert any(f'class="titre-question">{q["texte"]}<' in m.value for m in at.markdown)
    # seulement le titre et les réponses : aucune phrase d'aide
    assert not any(p in phrases_affichees(at) for p in PHRASES_SUPPRIMEES)
    # sans réponse : bouton grisé, message dessous, aucun « Passer », rien de coché par défaut
    assert suivant(at).disabled
    assert any(MESSAGE_REPONSE in i.value for i in at.info)
    assert not any("Passer" in b.label for b in at.button)
    assert not at.radio
    assert [b.label for b in cartes(at, q)] == q["options"]  # texte complet de chaque réponse
    assert not any(b.proto.type == "primary" for b in cartes(at, q))
    # avec une réponse : question suivante, ou directement le swipe après la dernière
    choisir(at, q["options"][0])
    assert not suivant(at).disabled and not at.info
    suivant(at).click().run()
    assert not at.exception
    if index == N - 1:
        assert at.session_state["ecran"] == "quiz" and at.session_state["qcm_fini"]
    else:
        assert at.session_state["qcm_index"] == index + 1


@pytest.mark.parametrize("cle", ["perso_pratique_theorie", "perso_encadrement", "perso_seul_groupe"])
def test_choix_unique_carte_de_droite_enregistree(cle):
    index = next(i for i, q in enumerate(QUESTIONS) if q["cle"] == cle)
    q = QUESTIONS[index]
    at = qcm_a_la_question(index)
    colonnes = colonnes_de(at, q["options"])
    assert len(colonnes) == 2
    moitie = (len(q["options"]) + 1) // 2
    assert [b.label for b in colonnes[0].button] == q["options"][:moitie]
    assert [b.label for b in colonnes[1].button] == q["options"][moitie:]
    option = q["options"][moitie]  # 1re carte de la colonne de droite
    next(b for b in colonnes[1].button if b.label == option).click().run()
    assert at.session_state[cle] == option  # même clé, même valeur qu'avec st.radio
    assert [b.label for b in cartes(at, q) if b.proto.type == "primary"] == [option]
    choisir(at, q["options"][0])  # choix unique : remplace le précédent
    assert at.session_state[cle] == q["options"][0]
    assert [b.label for b in cartes(at, q) if b.proto.type == "primary"] == [q["options"][0]]


@pytest.mark.parametrize("cle", ["interets_matieres_aimees", "matieres_difficiles", "qualite_vie",
                                 "ambition_court_terme", "ambition_long_terme"])
def test_choix_multiple_en_cartes(cle):
    index = next(i for i, q in enumerate(QUESTIONS) if q["cle"] == cle)
    q = QUESTIONS[index]
    at = qcm_a_la_question(index)
    colonnes = colonnes_de(at, q["options"])
    assert len(colonnes) == 2
    droite = colonnes[1].button[0].label
    choisir(at, droite)
    choisir(at, q["options"][0])
    # même clé, même valeur qu'avec st.pills : une liste, dans l'ordre des options
    assert at.session_state[cle] == [o for o in q["options"] if o in (droite, q["options"][0])]
    assert sorted(b.label for b in cartes(at, q) if b.proto.type == "primary") == sorted([droite, q["options"][0]])
    choisir(at, droite)  # 2e clic : décoche
    assert at.session_state[cle] == [q["options"][0]]


def test_question_9_en_une_colonne_texte_complet():
    index = next(i for i, q in enumerate(QUESTIONS) if q["cle"] == "remuneration_rapide")
    q = QUESTIONS[index]
    at = qcm_a_la_question(index)
    assert f"Question {DEJA + index + 1} / {DEJA + N}" in at.get("progress")[0].proto.text
    assert colonnes_de(at, q["options"]) == []  # 1 colonne pleine largeur : pas de st.columns
    assert [b.label for b in cartes(at, q)] == q["options"]  # chaque réponse en entier
    choisir(at, general.REMU_ALTERNANCE)
    assert at.session_state["remuneration_rapide"] == general.REMU_ALTERNANCE
    assert reponses_depuis(at.session_state)["famille_travailler"] == "Oui"  # score de Pablo inchangé
    suivant(at).click().run()
    assert at.session_state["ecran"] == "quiz"  # dernière question → directement le swipe


def test_precedent_depuis_la_1re_question_du_qcm_revient_a_la_presentation():
    at = qcm_a_la_question(0)
    at.session_state["etape"] = "objectif"
    at.run()
    next(b for b in at.button if b.label.startswith("← Précédent")).click().run()
    assert at.session_state["ecran"] == "presentation" and at.session_state["etape"] == "objectif"
    assert f"Question {DEJA} / {DEJA + N}" in at.get("progress")[0].proto.text


def test_reponse_retrouvee_apres_precedent():
    index = next(i for i, q in enumerate(QUESTIONS) if q["cle"] == "remuneration_rapide")
    at = qcm_a_la_question(index)
    choisir(at, general.REMU_ALTERNANCE)
    next(b for b in at.button if b.label.startswith("← Précédent")).click().run()
    assert at.session_state["qcm_index"] == index - 1
    at.session_state["qcm_index"] = index
    at.run()
    assert [b.label for b in cartes(at, QUESTIONS[index]) if b.proto.type == "primary"] == [general.REMU_ALTERNANCE]


def test_autre_demande_un_texte():
    at = qcm_a_la_question(0)
    choisir(at, "Maths")
    choisir(at, "Autre")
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
    choisir(at, "Autre")
    next(t for t in at.text_input if t.label == "Précise « Autre »").set_value("Latin").run()
    assert at.session_state["w_q_autre_interets_matieres_aimees"] == "Latin"
    at.session_state["ecran"] = "resultat"
    at.run()
    next(b for b in at.button if b.label == "↺ Recommencer").click().run()
    assert "w_q_autre_interets_matieres_aimees" not in at.session_state
    assert "interets_matieres_aimees" not in at.session_state


def test_presentation_sans_phrase_d_aide():
    at = AppTest.from_file(MAIN, default_timeout=60)
    at.session_state["ecran"] = "presentation"
    for etape in ["pseudo", "age", "situation", "diplomes", "objectif"]:
        at.session_state["etape"] = etape
        at.run()
        assert not at.exception
        assert not any(p in phrases_affichees(at) for p in PHRASES_SUPPRIMEES), etape
        assert not any("Passer" in b.label for b in at.button)
        assert any('class="titre-question"' in m.value for m in at.markdown)
