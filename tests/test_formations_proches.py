from pathlib import Path

import pytest

from engine.colonnes import A_COMPLETER, FICHIER_REPONSES_CENTRES
from engine.formations_proches import (
    base_metier,
    charger_formations,
    formations_proches,
    message_centres,
    message_formations,
    metiers_cites,
)

DATA = Path(__file__).resolve().parent.parent / "data"

# Table réponse -> centre d'intérêt « à refaire » (docs/DONNEES.md) : les tests de classement
# par centres d'intérêt sont mis en attente tant qu'elle est absente.
en_attente_des_liens = pytest.mark.skipif(
    not (DATA / FICHIER_REPONSES_CENTRES).exists(),
    reason=f"En attente de la table réponses -> centres d'intérêt : {FICHIER_REPONSES_CENTRES} absent")

ARTS = {"interets_loisirs": ["Dessin"], "perso_qualites": ["Créatif·ve"], "interets_matieres_aimees": ["Arts"]}


# --- Tests sur les nouvelles tables (formations.csv + metiers_onisep.csv + centres_interet.csv)

def test_nouvelles_tables_presentes():
    assert message_formations() is None


def test_liens_formation_centres_deduits_des_metiers():
    d = charger_formations()
    assert len(d["centres_de"]) > 0
    cod, centres = next(iter(d["centres_de"].items()))
    assert cod in d["formations"].index
    assert all(c in d["libelles"] and f >= 1 for c, f in centres)


def test_sans_reponse_ne_plante_pas():
    assert formations_proches({}) == []


def test_base_metier_et_metier_cite():
    assert base_metier("illustrateur/trice") == "illustrateur"
    assert base_metier("chef/fe comptable") == "chef comptable"
    assert "infirmier/ère" in [nom for _, _, nom in metiers_cites("infirmière")]
    assert metiers_cites("Pas encore d'idée") == []


def test_metier_cite_ajoute_un_bonus():
    res = formations_proches({"ambition_metiers": "infirmière"})
    assert res and any("infirmier" in r for r in res[0]["raisons"])
    assert all(r["lien_parcoursup"].startswith("https://") for r in res)
    assert "Parcoursup 2025" in res[0]["source"]


def test_metier_cite_et_filtre_domaine():
    res = formations_proches({"ambition_metiers": "infirmière"}, domaine="sante", n=50)
    assert res and all("sante" in r["domaines"].split(";") for r in res)


def test_colonne_absente_donne_information_a_completer(tmp_path):
    import pandas as pd
    for nom in ["formations.csv", "metiers_onisep.csv", "centres_interet.csv"]:
        df = pd.read_csv(DATA / nom, dtype=str, keep_default_na=False)
        if nom == "formations.csv":
            df = df.drop(columns=["internat"])
        df.to_csv(tmp_path / nom, index=False)
    d = charger_formations(tmp_path)
    assert (d["formations"]["internat"] == A_COMPLETER).all()
    res = formations_proches({"ambition_metiers": "infirmière"}, donnees=d)
    assert res and res[0]["internat"] == A_COMPLETER


def test_message_centres_si_table_absente():
    if (DATA / FICHIER_REPONSES_CENTRES).exists():
        assert message_centres() is None
    else:
        assert A_COMPLETER in message_centres()


# --- Tests du classement par centres d'intérêt (en attente de la table réponses -> centres)

@en_attente_des_liens
def test_centres_interet_donnent_10_formations_avec_raisons():
    res = formations_proches(ARTS)
    assert len(res) == 10
    assert all(r["raisons"] and r["lien_parcoursup"].startswith("https://") for r in res)


@en_attente_des_liens
def test_proximite_passe_avant_a_score_egal():
    rep = {**ARTS, "geo_departement": "Finistère"}
    res = formations_proches(rep, n=30)
    for a, b in zip(res, res[1:]):
        if a["score"] == b["score"]:
            ordre = ["ton département", "ta région", "ailleurs"]
            assert ordre.index(a["proximite"]) <= ordre.index(b["proximite"])


@en_attente_des_liens
def test_contraintes_ajoutent_sans_exclure():
    base = {c["cod_aff_form"] for c in formations_proches(ARTS, n=10_000)}
    avec = formations_proches({**ARTS, "famille_cout": "Un vrai frein", "famille_travailler": "Oui"}, n=10_000)
    assert {c["cod_aff_form"] for c in avec} == base


@en_attente_des_liens
def test_filtre_domaine():
    res = formations_proches(ARTS, domaine="arts_design_communication")
    assert res and all("arts_design_communication" in r["domaines"].split(";") for r in res)
