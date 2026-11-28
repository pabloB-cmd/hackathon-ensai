from pathlib import Path

import pandas as pd
import pytest

from engine.colonnes import A_COMPLETER, FICHIER_METIERS, FICHIER_REPONSES_CENTRES, M_FORMATIONS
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

# metiers.csv (équipe) n'a pas de colonne formations_parcoursup (codes Parcoursup des métiers) :
# les tests qui en ont besoin sont mis en attente tant qu'elle est absente.
en_attente_metiers_parcoursup = pytest.mark.skipif(
    M_FORMATIONS not in pd.read_csv(DATA / FICHIER_METIERS, nrows=0).columns,
    reason=f"En attente du lien métier -> formations Parcoursup : colonne {M_FORMATIONS} absente de {FICHIER_METIERS}")

ARTS = {"interets_loisirs": ["Dessin"], "perso_qualites": ["Créatif·ve"], "interets_matieres_aimees": ["Arts"]}


# --- Tests sur les tables formations.csv + metiers.csv + centres_interet.csv

def test_nouvelles_tables_presentes():
    assert message_formations() is None


@en_attente_metiers_parcoursup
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
    assert "infirmier_ide" in [i for _, i, _ in metiers_cites("infirmier diplômé d'État")]
    assert metiers_cites("Pas encore d'idée") == []


def test_metier_cite_sans_lien_parcoursup_aucune_formation_inventee():
    if M_FORMATIONS in pd.read_csv(DATA / FICHIER_METIERS, nrows=0).columns:
        pytest.skip("lien métier -> Parcoursup présent : voir test_metier_cite_ajoute_un_bonus")
    assert charger_formations()["centres_de"] == {}
    assert formations_proches({"ambition_metiers": "infirmier diplômé d'État"}) == []


@en_attente_metiers_parcoursup
def test_metier_cite_ajoute_un_bonus():
    res = formations_proches({"ambition_metiers": "infirmière"})
    assert res and any("infirmier" in r for r in res[0]["raisons"])
    assert all(r["lien_parcoursup"].startswith("https://") for r in res)
    assert "Parcoursup 2025" in res[0]["source"]


@en_attente_metiers_parcoursup
def test_metier_cite_et_filtre_domaine():
    res = formations_proches({"ambition_metiers": "infirmière"}, domaine="sante", n=50)
    assert res and all("sante" in r["domaines"].split(";") for r in res)


def test_colonne_absente_donne_information_a_completer(tmp_path):
    for nom in ["formations.csv", FICHIER_METIERS, "centres_interet.csv"]:
        df = pd.read_csv(DATA / nom, dtype=str, keep_default_na=False)
        if nom == "formations.csv":
            df = df.drop(columns=["internat"])
        df.to_csv(tmp_path / nom, index=False)
    d = charger_formations(tmp_path)
    assert (d["formations"]["internat"] == A_COMPLETER).all()
    # colonnes métiers absentes (centres, codes Parcoursup) : aucun faux code « Information à compléter »
    assert all(not codes for codes in d["metier_vers_formations"].values())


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
