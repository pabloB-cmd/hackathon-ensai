"""Précision de la formation en cours et des diplômes obtenus (engine/precisions.py)."""

import pytest

from engine.demarrage import SPECIALITES, charger_diplomes, charger_situations
from engine.precisions import (
    AUTRE, AUTRE_MAX, ECOLE, ECOLE_COMMERCE, ECOLE_INGENIEURS, LISTE, MULTI, TEXTE, filieres_cpge,
    formations_suivies,
    mentions_licence, nettoyer_detail, nettoyer_reponse, options_affichees, precision_diplome,
    precision_situation, resume_reponse, specialites_bts, specialites_but,
)
from engine.score_metiers import POIDS_CONTINUITE, classer, criteres_metier

DEJA_PRECISES_SITUATIONS = {"6e", "5e", "4e", "3e", "Seconde générale et technologique", "Première générale",
                            "Terminale générale", "Sans activité",
                            "En recherche d'emploi ou de formation"}
DEJA_PRECIS_DIPLOMES = {"Aucun diplôme", "Brevet (DNB)", "DAEU (diplôme d'accès aux études universitaires)",
                        "Autre diplôme reconnu par l'État"}


@pytest.mark.parametrize("situation", list(charger_situations()["libelle"]))
def test_chaque_situation_a_une_precision_ou_est_deja_precise(situation):
    spec = precision_situation(situation)
    if situation in DEJA_PRECISES_SITUATIONS or "technologique —" in situation:
        assert spec is None
        return
    assert spec is not None, situation
    if spec["type"] == TEXTE:  # PASS : pas de liste dans Parcoursup, seulement le champ libre
        return
    assert len(spec["options"]) >= 5, situation
    assert options_affichees(spec)[-1] == AUTRE
    assert spec["source"]


@pytest.mark.parametrize("diplome", list(charger_diplomes()["libelle"]))
def test_chaque_diplome_a_une_precision_ou_est_deja_precis(diplome):
    spec = precision_diplome(diplome, SPECIALITES)
    if diplome in DEJA_PRECIS_DIPLOMES or diplome.startswith("Bac technologique"):
        assert spec is None
        return
    assert spec is not None, diplome
    if spec["type"] == ECOLE:
        assert spec["options"] == [ECOLE_INGENIEURS, ECOLE_COMMERCE]
        assert all(len(liste) >= 10 for liste in spec["sous_listes"].values())
    else:
        assert len(spec["options"]) >= 5, diplome


def test_listes_parcoursup_reelles():
    assert "Comptabilité et gestion" in specialites_bts()
    assert "Informatique" in specialites_but()
    assert {"MPSI", "PCSI", "MP2I", "BCPST"} <= set(filieres_cpge())
    assert {"Droit", "Mathématiques"} <= set(mentions_licence())
    assert precision_situation("BTS")["source"].startswith("RÉEL")
    assert precision_situation("École d'ingénieurs")["source"].startswith("HYPOTHÈSE")


def test_specialites_ecoles_ingenieurs_et_commerce():
    assert "Informatique et numérique" in precision_situation("École d'ingénieurs")["options"]
    assert "Finance" in precision_situation("École de commerce")["options"]
    spec = precision_diplome("Diplôme d'école (ingénieurs, commerce…)")
    assert "Mécanique" in options_affichees(spec, ECOLE_INGENIEURS)
    assert options_affichees(spec, ECOLE_COMMERCE)[-1] == AUTRE


def test_nettoyer_reponse_liste_et_autre():
    spec = precision_situation("BTS")
    assert nettoyer_reponse(spec, {"precision": "Comptabilité et gestion", "autre": "x"}) == {
        "precision": "Comptabilité et gestion", "autre": ""}
    assert nettoyer_reponse(spec, {"precision": "Inventée"}) is None
    long = "a" * 200
    assert nettoyer_reponse(spec, {"precision": AUTRE, "autre": f"  {long} "}) == {
        "precision": AUTRE, "autre": "a" * AUTRE_MAX}


def test_nettoyer_reponse_multi_texte_ecole():
    bac = precision_diplome("Bac général", SPECIALITES)
    assert bac["type"] == MULTI
    trois = ["Mathématiques", "Physique-chimie", "Arts", "Inventée"]
    assert nettoyer_reponse(bac, {"precision": trois}) == {"precision": ["Mathématiques", "Physique-chimie"]}
    pass_ = precision_situation("PASS (parcours d'accès spécifique santé)")
    assert nettoyer_reponse(pass_, {"autre": " Droit "}) == {"precision": None, "autre": "Droit"}
    assert nettoyer_reponse(pass_, {"autre": "  "}) is None
    ecole = precision_diplome("Diplôme d'école (ingénieurs, commerce…)")
    assert nettoyer_reponse(ecole, {"ecole": ECOLE_COMMERCE, "precision": "Finance"}) == {
        "precision": "Finance", "autre": "", "ecole": ECOLE_COMMERCE}
    # spécialité d'ingénieur avec une école de commerce : spécialité retirée, école gardée
    assert nettoyer_reponse(ecole, {"ecole": ECOLE_COMMERCE, "precision": "Mécanique"}) == {
        "precision": None, "autre": "", "ecole": ECOLE_COMMERCE}
    assert nettoyer_reponse(ecole, {"ecole": "Inventée"}) is None


def test_nettoyer_detail_garde_seulement_ce_qui_est_coherent():
    detail = {
        "en_cours": {"type": "BTS", "precision": "Comptabilité et gestion"},
        "obtenus": {"BTS": {"precision": "Comptabilité et gestion"}, "Licence": {"precision": "Droit"}},
    }
    propre = nettoyer_detail(detail, "BTS", ["BTS"])
    assert propre == {"en_cours": {"type": "BTS", "precision": "Comptabilité et gestion", "autre": ""},
                      "obtenus": {"BTS": {"precision": "Comptabilité et gestion", "autre": ""}}}
    # la situation a changé depuis : la précision ne vaut plus rien
    assert nettoyer_detail(detail, "Master", [])["en_cours"] == {}
    assert nettoyer_detail(None, None, None) == {"en_cours": {}, "obtenus": {}}


def test_resume_reponse():
    assert resume_reponse({"precision": "Finance", "ecole": ECOLE_COMMERCE}) == "École de commerce — Finance"
    assert resume_reponse({"precision": AUTRE, "autre": "Robotique"}) == "Autre : Robotique"
    assert resume_reponse({"precision": ["Mathématiques", "SES"]}) == "Mathématiques, SES"
    assert resume_reponse(None) == ""


def test_types_de_precision():
    assert precision_situation("Licence — L2")["type"] == LISTE
    assert precision_situation("Terminale technologique — STMG") is None


# --- Continuité (formations suivies → moteur de score) -------------------------------------------


def test_formations_suivies_listes_parcoursup_seulement():
    detail = {"en_cours": {"type": "BUT", "precision": "Informatique"},
              "obtenus": {"BTS": {"precision": "Comptabilité et gestion"},
                          "Master": {"precision": "Droit-économie-gestion"},  # grand domaine : trop large
                          "Diplôme d'école (ingénieurs, commerce…)": {"ecole": ECOLE_COMMERCE,
                                                                     "precision": "Finance"}}}
    suivies = formations_suivies(detail)
    assert [t for t, _ in suivies] == ["Dans la continuité de ta formation actuelle (BUT Informatique)",
                                       "Dans la continuité de ton diplôme (BTS Comptabilité et gestion)"]
    assert all(codes for _, codes in suivies)


def test_formations_suivies_reorientation_et_autre():
    detail = {"en_cours": {"type": "BUT", "precision": "Informatique"},
              "obtenus": {"BTS": {"precision": AUTRE, "autre": "Robotique"}}}
    assert formations_suivies(detail, "Me réorienter") == []  # on ne pousse pas vers ce qu'on quitte
    assert len(formations_suivies(detail, "Première orientation")) == 1
    assert formations_suivies(None) == []


def test_critere_continuite_un_seul_bonus():
    infos = {"cods": {"1", "2"}, "duree_min": None, "apprentissage": 0, "departements": {}, "filis": set(),
             "filis_duree_min": []}
    suivies = [("Raison A", {"2"}), ("Raison B", {"1"})]
    criteres = criteres_metier({"metier": "X"}, infos, {}, {}, {}, {}, None, suivies)
    assert criteres == [(POIDS_CONTINUITE, "Raison A")]
    assert criteres_metier({"metier": "X"}, infos, {}, {}, {}, {}, None, [("C", {"9"})]) == []
    # sans « cods » (infos fournies par un ancien appel) : pas d'erreur, pas de bonus
    infos.pop("cods")
    assert criteres_metier({"metier": "X"}, infos, {}, {}, {}, {}, None, suivies) == []


def test_classer_met_devant_les_metiers_dans_la_continuite():
    infos = {"duree_min": None, "apprentissage": 0, "departements": {}, "filis": set(), "filis_duree_min": []}
    metiers = [{"id_metier": "a", "metier": "Alpha", "types_formations": []},
               {"id_metier": "b", "metier": "Bêta", "types_formations": []}]
    par_metier = {"a": {**infos, "cods": {"1"}}, "b": {**infos, "cods": {"2"}}}
    resultat = classer(metiers, {}, {}, {}, {}, par_metier, suivies=[("Continuité", {"2"})])
    assert [m["id_metier"] for m in resultat] == ["b", "a"]
    assert resultat[0]["pourquoi"] == "Continuité"


def test_secteur_en_emploi():
    spec = precision_situation("En emploi")
    assert spec["label"] == "Dans quel secteur travailles-tu ?"
    assert len(spec["options"]) == 12 and options_affichees(spec)[-1] == AUTRE
    assert spec["source"].startswith("HYPOTHÈSE")
    reponse = {"type": "En emploi", "precision": "BTP"}
    assert nettoyer_detail({"en_cours": reponse}, "En emploi", [])["en_cours"] == {
        "type": "En emploi", "precision": "BTP", "autre": ""}
    assert formations_suivies({"en_cours": reponse}) == []  # un secteur n'est pas une formation
