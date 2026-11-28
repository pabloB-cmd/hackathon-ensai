import pandas as pd
import pytest

from engine.profil import (
    BONUS_CARTES,
    BONUS_TEXTE,
    NON,
    OUI,
    RACINE,
    bonus_cartes,
    POIDS_PASSE_DEBLOCAGE,
    POIDS_PASSE_OUI,
    POIDS_PASSE_VUES,
    SEUIL_FIABLE,
    ajustements_texte,
    cartes_comptees,
    menu_debloque,
    ordre_cartes,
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


def test_passe_demi_reponse_neutre():
    # R : 1 👍 + 1 ⏭ → (1 + 0,25) / (1 + 0,5)
    scores = calculer_scores({"r1": "oui", "r2": "passe"}, CARTES)
    assert scores["R"] == pytest.approx((1 + POIDS_PASSE_OUI) / (1 + POIDS_PASSE_VUES))
    # un type avec seulement des ⏭ → score neutre 0,5
    assert calculer_scores({"c1": "passe"}, CARTES)["C"] == pytest.approx(0.5)
    # 👎 + ⏭ → 0,25 / 1,5
    assert calculer_scores({"r1": "non", "r2": "passe"}, CARTES)["R"] == pytest.approx(0.25 / 1.5)


def test_poids_passe_constantes():
    assert (POIDS_PASSE_DEBLOCAGE, POIDS_PASSE_VUES, POIDS_PASSE_OUI) == (0.5, 0.5, 0.25)


def test_type_sans_reponse_absent():
    scores = calculer_scores({"r1": "oui"}, CARTES)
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
    scores = calculer_scores({"r1": "non", "r2": "non"}, CARTES)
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
    assert {"id", "nom", "codes_riasec", "emoji", "description", "metiers"} <= set(d.columns)
    assert len(d) == 14 and d["id"].is_unique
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


def test_mots_cles_pour_les_14_domaines():
    assert set(charger_mots_cles()) == set(charger_domaines()["id"])


def test_chaque_domaine_a_des_formations():
    formations = pd.read_csv(RACINE / "data" / "formations.csv", dtype=str, keep_default_na=False,
                             usecols=["domaines"])
    presents = set(formations["domaines"].str.split(";").explode())
    assert set(charger_domaines()["id"]) <= presents


@pytest.mark.parametrize("id_domaine", list(charger_domaines()["id"]))
def test_chaque_domaine_atteignable(id_domaine):
    """👍 sur les cartes d'un domaine et 👎 sur toutes les autres → ce domaine sort 1er."""
    cartes, domaines = charger_cartes(), charger_domaines()
    reponses = {i: (OUI if d == id_domaine else NON) for i, d in zip(cartes["id"], cartes["domaine_exemple"])}
    ajustements = {d: {"bonus": b} for d, b in bonus_cartes(reponses, cartes).items()}
    top = meilleurs_domaines(calculer_scores(reponses, cartes), domaines, n=3, ajustements=ajustements)
    assert top.iloc[0]["id"] == id_domaine


def test_bonus_cartes():
    cartes = pd.DataFrame({"id": ["1", "2", "3"], "type_riasec": ["R", "R", "I"],
                           "domaine_exemple": ["a", "a", "b"]})
    bonus = bonus_cartes({"1": OUI, "2": NON, "3": NON}, cartes)
    assert bonus == {"a": pytest.approx(BONUS_CARTES / 2)}  # b sans 👍 : absent
    assert bonus_cartes({}, cartes) == {}


def test_cartes_csv_valide():
    df = charger_cartes()
    assert {"id", "texte", "type_riasec", "domaine_exemple"} <= set(df.columns)
    assert set(df["type_riasec"]) <= set("RIASEC")
    assert df["id"].is_unique


def test_cartes_csv_100_cartes_equilibrees():
    df = charger_cartes()
    assert len(df) == 100
    assert df["id"].tolist() == [str(i) for i in range(1, 101)]
    par_type = df["type_riasec"].value_counts()
    assert set(par_type.index) == set("RIASEC")
    assert all(16 <= n <= 17 for n in par_type)
    # Les 14 domaines ont chacun au moins 4 cartes.
    assert set(df["domaine_exemple"]) == set(charger_domaines()["id"])
    assert df["domaine_exemple"].value_counts().min() >= 4
    assert df["texte"].str.strip().str.len().gt(0).all()
    assert df.loc[20:, "texte"].str.startswith("Tu ").all()  # nouvelles cartes à la 2e personne


def test_ordre_cartes_equilibre_et_reproductible():
    df = charger_cartes()
    ordre = ordre_cartes(df, graine=42)
    assert sorted(ordre) == sorted(df["id"])
    types = dict(zip(df["id"], df["type_riasec"]))
    assert {types[i] for i in ordre[:6]} == set("RIASEC")
    for debut in range(0, 96, 6):  # chaque bloc de 6 couvre les 6 types
        assert {types[i] for i in ordre[debut:debut + 6]} == set("RIASEC")
    assert ordre == ordre_cartes(df, graine=42)
    assert ordre != ordre_cartes(df, graine=7)
    assert ordre_cartes(df.iloc[0:0]) == []


def test_cartes_comptees_passe_vaut_une_demi_carte():
    assert cartes_comptees({}) == 0
    huit = {str(i): ("oui" if i % 2 else "non") for i in range(8)}
    trois_passe = {f"p{i}": "passe" for i in range(3)}
    assert cartes_comptees({**huit, **trois_passe}) == 9.5
    assert not menu_debloque(True, cartes_comptees({**huit, **trois_passe}))
    quatre_passe = {f"p{i}": "passe" for i in range(4)}
    assert cartes_comptees({**huit, **quatre_passe}) == 10  # 8 👍/👎 + 4 ⏭
    assert menu_debloque(True, cartes_comptees({**huit, **quatre_passe}))
    assert not menu_debloque(True, cartes_comptees({str(i): "passe" for i in range(19)}))


def test_menu_debloque():
    assert not menu_debloque(False, 0)
    assert not menu_debloque(True, SEUIL_FIABLE - 1)
    assert menu_debloque(True, SEUIL_FIABLE)
    assert menu_debloque(True, 100)
    assert not menu_debloque(False, 100)
