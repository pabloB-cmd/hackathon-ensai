import pandas as pd
import pytest

from engine.profil import (
    BONUS_TEXTE,
    ajustements_texte,
    charger_mots_cles,
    detecter_domaines,
    calculer_scores,
    charger_cartes,
    charger_domaines,
    expliquer_domaine,
    meilleurs_domaines,
    rang_texte,
    score_domaine,
)


def test_rang_texte():
    assert [rang_texte(n) for n in (1, 2, 3)] == ["1er", "2e", "3e"]

CARTES = pd.DataFrame(
    {
        "id": ["r1", "r2", "i1", "i2", "c1"],
        "type_riasec": ["R", "R", "I", "I", "C"],
    }
)


def test_score_simple():
    scores = calculer_scores({"r1": "oui", "r2": "non", "i1": "oui", "i2": "oui"}, CARTES)
    assert scores["R"] == 0.5
    assert scores["I"] == 1.0


def test_passe_ne_compte_pas():
    scores = calculer_scores({"r1": "oui", "r2": "passe"}, CARTES)
    assert scores["R"] == 1.0


def test_type_sans_reponse_absent():
    scores = calculer_scores({"r1": "oui", "c1": "passe"}, CARTES)
    assert "C" not in scores
    assert "A" not in scores


def test_premier_type_compte_double():
    scores = {"I": 0.5, "C": 1.0}
    assert score_domaine(scores, "IC") == pytest.approx(2.0)
    assert score_domaine(scores, "CI") == pytest.approx(2.5)


def test_meilleurs_domaines():
    domaines = pd.DataFrame({"id": ["d1", "d2", "d3"], "nom": ["a", "b", "c"], "codes_riasec": ["R", "IC", "C"]})
    top = meilleurs_domaines({"I": 1.0, "C": 0.5}, domaines, n=2)
    # d2 (IC) = 2×1 + 0.5 = 2.5 ; d3 (C) = 0.5 ; d1 (R) = 0
    assert list(top["id"]) == ["d2", "d3"]


def test_aucun_oui_aucun_domaine():
    domaines = pd.DataFrame({"id": ["d1"], "nom": ["a"], "codes_riasec": ["R"]})
    scores = calculer_scores({"r1": "non", "r2": "passe"}, CARTES)
    assert meilleurs_domaines(scores, domaines).empty


CARTES_TEXTE = pd.DataFrame(
    {
        "id": ["1", "2", "3", "4"],
        "texte": ["carte I autre domaine", "carte C du domaine", "carte I du domaine", "carte A"],
        "type_riasec": ["I", "C", "I", "A"],
        "domaine_exemple": ["sante", "donnees", "donnees", "arts"],
    }
)


def test_expliquer_domaine_ordre_et_filtre():
    reponses = {"1": "oui", "2": "oui", "3": "oui", "4": "oui"}
    raisons = expliquer_domaine("donnees", "IC", reponses, CARTES_TEXTE)
    # cartes du domaine d'abord (1er type I avant C), puis la carte I d'un autre domaine ; la carte A est exclue
    assert raisons == ["carte I du domaine", "carte C du domaine", "carte I autre domaine"]


def test_expliquer_domaine_ignore_non_et_passe():
    reponses = {"1": "non", "2": "passe", "3": "oui"}
    assert expliquer_domaine("donnees", "IC", reponses, CARTES_TEXTE) == ["carte I du domaine"]
    assert expliquer_domaine("arts", "A", reponses, CARTES_TEXTE) == []


def test_max_raisons():
    reponses = {"1": "oui", "2": "oui", "3": "oui"}
    assert len(expliquer_domaine("donnees", "IC", reponses, CARTES_TEXTE, max_raisons=2)) == 2


def test_domaines_csv_valide():
    d = charger_domaines()
    assert {"id", "nom", "codes_riasec", "description", "metiers", "source_url", "date_info"} <= set(d.columns)
    assert d["id"].is_unique
    assert all(c and set(c) <= set("RIASEC") for c in d["codes_riasec"])
    assert set(charger_cartes()["domaine_exemple"]) <= set(d["id"])


MOTS_CLES = {
    "sante": ["pass", "médecine"],
    "commerce_gestion": ["économie", "commerce"],
    "droit_politique": ["droit"],
}


def test_detection_sans_accents_ni_majuscules():
    assert detecter_domaines("J'adore l'ECONOMIE", MOTS_CLES) == {"commerce_gestion": ["économie"]}
    assert detecter_domaines("la Médecine", MOTS_CLES) == {"sante": ["médecine"]}


def test_detection_mot_entier():
    assert detecter_domaines("je suis passionné de foot", MOTS_CLES) == {}
    assert detecter_domaines("les droits humains", MOTS_CLES) == {"droit_politique": ["droit"]}
    assert detecter_domaines("", MOTS_CLES) == {}


def test_ajustements_bonus_malus_non_cumules():
    aj = ajustements_texte(["médecine, médecine et PASS", "le commerce"], "surtout pas le droit", MOTS_CLES)
    assert aj["sante"]["bonus"] == pytest.approx(BONUS_TEXTE)
    assert aj["commerce_gestion"]["bonus"] == pytest.approx(BONUS_TEXTE)
    assert aj["droit_politique"]["bonus"] == pytest.approx(-BONUS_TEXTE)
    assert aj["droit_politique"]["negatifs"] == ["droit"]
    assert set(aj["sante"]["positifs"]) == {"pass", "médecine"}


def test_ajustement_change_ordre_et_exclut_refus():
    domaines = pd.DataFrame({"id": ["d1", "d2"], "nom": ["a", "b"], "codes_riasec": ["R", "I"]})
    scores = {"R": 0.5, "I": 0.4}
    assert list(meilleurs_domaines(scores, domaines)["id"]) == ["d1", "d2"]
    aj = {"d2": {"bonus": 0.5}}
    assert list(meilleurs_domaines(scores, domaines, ajustements=aj)["id"]) == ["d2", "d1"]
    refus = {"d1": {"bonus": -1.5}}
    assert list(meilleurs_domaines(scores, domaines, ajustements=refus)["id"]) == ["d2"]


def test_mots_cles_csv_coherent_avec_domaines():
    mots = charger_mots_cles()
    assert mots and all(mots.values())
    assert set(mots) <= set(charger_domaines()["id"])


def test_cartes_csv_valide():
    df = charger_cartes()
    assert {"id", "texte", "type_riasec", "domaine_exemple"} <= set(df.columns)
    assert set(df["type_riasec"]) <= set("RIASEC")
    assert df["id"].is_unique
