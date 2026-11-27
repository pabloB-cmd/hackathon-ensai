import pandas as pd
import pytest

from engine.profil import calculer_scores, charger_cartes, meilleurs_domaines, score_domaine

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


def test_cartes_csv_valide():
    df = charger_cartes()
    assert {"id", "texte", "type_riasec", "domaine_exemple"} <= set(df.columns)
    assert set(df["type_riasec"]) <= set("RIASEC")
    assert df["id"].is_unique
