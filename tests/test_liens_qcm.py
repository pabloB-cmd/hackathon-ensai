"""Chaque clé des 5 QCM a un effet réel, ou elle est documentée (engine/effets_qcm.py)."""

from pathlib import Path

import pytest

from engine import opportunites
from engine.effets_qcm import EFFETS, FORMATIONS, METIERS, NOTE, OPPORTUNITES
from engine.metiers import (
    CLES_TEXTE, _scores_metiers, charger_donnees, charger_formations_metier, condition_formation, normaliser_choix,
)
from engine.questionnaires import toutes_les_cles
from engine.score_metiers import classer

RACINE = Path(__file__).resolve().parent.parent
CODE_METIERS = "".join((RACINE / "engine" / f).read_text(encoding="utf-8")
                       for f in ["score_metiers.py", "metiers.py"])
DEP_TEST = "Ille-et-Vilaine"


def test_chaque_cle_est_documentee():
    assert set(EFFETS) == set(toutes_les_cles())
    assert all(EFFETS[c] for c in EFFETS), "une clé sans effet doit être retirée du QCM"


def _cles_csv(donnees, positif=True):
    liens = donnees["liens"]
    return set(liens.loc[(liens["poids"] > 0) if positif else (liens["poids"] <= 0), "cle_question"])


@pytest.mark.parametrize("cle", sorted(EFFETS))
def test_effet_documente_branche(cle):
    effets = EFFETS[cle]
    metiers, formations = charger_donnees(), charger_formations_metier()
    if METIERS in effets:
        assert cle in _cles_csv(metiers) or f'"{cle}"' in CODE_METIERS
    if FORMATIONS in effets:
        assert cle in _cles_csv(formations) or cle == "geo_departement"
    if OPPORTUNITES in effets:
        assert cle in {r[0] for r in opportunites.REGLES}
    if NOTE in effets:
        assert cle in _cles_csv(metiers, False) | _cles_csv(formations, False)


def test_chaque_lien_metier_touche_au_moins_un_metier():
    donnees = charger_donnees()
    morts = []
    for i, ligne in donnees["liens"].iterrows():
        if ligne["poids"] <= 0 or ligne["cle_question"] in CLES_TEXTE:
            continue
        score, _, _ = _scores_metiers({ligne["cle_question"]: [ligne["reponse"]]},
                                      {**donnees, "liens": donnees["liens"].loc[[i]]})
        if not score:
            morts.append(f"{ligne['cle_question']} = {ligne['reponse']} -> {ligne['cible']}")
    assert not morts, morts


def test_chaque_regle_formation_vise_une_colonne_et_des_formations():
    donnees = charger_formations_metier()
    formations = donnees["formations"]
    dep = normaliser_choix(DEP_TEST)
    region = donnees["region_du_dep"][dep]
    mortes = []
    for r in donnees["liens"].itertuples():
        if r.poids <= 0:
            continue
        if r.colonne not in formations.columns or not any(
                condition_formation(r.condition, v, dep, region) for v in formations[r.colonne].unique()):
            mortes.append(f"{r.cle_question} = {r.reponse} -> {r.colonne} {r.condition}")
    assert not mortes, mortes


def test_metiers_secondaires_toujours_sous_les_principaux():
    infos = {"duree_min": None, "filis_duree_min": [], "apprentissage": 0, "departements": {}, "filis": set()}
    base = {"domaine_principal": "sante", "domaines_secondaires": [], "types_formations": [], "notes": [],
            "salaire": "", "marcheActuel": "", "previsionFinEtudes": "", "description": ""}
    metiers = [{**base, "id_metier": "p", "metier": "Infirmier", "secondaire": False},
               {**base, "id_metier": "s", "metier": "Steward", "domaine_principal": "accueil_tourisme",
                "secondaire": True}]
    ordre = classer(metiers, {"ambition_metiers": "steward"}, {}, {}, {},
                    infos_par_metier={"p": infos, "s": infos})
    assert ordre[1]["id_metier"] == "s" and ordre[1]["score"] > ordre[0]["score"]
