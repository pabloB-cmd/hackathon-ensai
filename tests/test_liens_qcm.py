"""Chaque clé du quiz de départ (questions 6 à 15) et du bloc Lieu a un effet branché (engine/effets_qcm.py).

L'effet réel sur l'ordre (vraies données) est vérifié dans tests/test_parcours_general.py.
"""

from pathlib import Path

import pytest

from engine import opportunites
from engine.effets_qcm import DEDUITES, EFFETS, EQUIVALENTES, FORMATIONS, LOCALISATION, METIERS, OPPORTUNITES
from engine.metiers import (
    CLES_TEXTE, _scores_metiers, charger_donnees, charger_formations_metier, condition_formation, normaliser_choix,
)
from engine.questionnaires import general, lieu, toutes_les_cles
from engine.score_metiers import classer

RACINE = Path(__file__).resolve().parent.parent
CODE_METIERS = "".join((RACINE / "engine" / f).read_text(encoding="utf-8")
                       for f in ["score_metiers.py", "metiers.py"])
DEP_TEST = "Ille-et-Vilaine"
DEDUITES_DE = {cle for d in general.DERIVEES.values() for cle in d}  # ambition_duree, famille_travailler


def test_chaque_cle_est_documentee():
    assert set(EFFETS) == set(toutes_les_cles())
    assert all(EFFETS[c] for c in EFFETS), "une clé sans effet doit être retirée du QCM"


def _cles_csv(donnees):
    liens = donnees["liens"]
    return set(liens.loc[liens["poids"] != 0, "cle_question"])


@pytest.mark.parametrize("cle", sorted(EFFETS))
def test_effet_documente_branche(cle):
    effets = EFFETS[cle]
    metiers, formations = charger_donnees(), charger_formations_metier()
    cles = DEDUITES_DE if DEDUITES in effets else {cle}
    if METIERS in effets:
        assert any(c in _cles_csv(metiers) or f'"{c}"' in CODE_METIERS for c in cles)
    if FORMATIONS in effets:
        assert any(c in _cles_csv(formations) or c == "geo_departement" for c in cles)
    if OPPORTUNITES in effets:
        assert any(c in {r[0] for r in opportunites.REGLES} for c in cles)
    if EQUIVALENTES in effets:
        assert cle == "geo_equivalent_ailleurs"
    if LOCALISATION in effets:  # code postal + commune → geo_departement et distance (engine/distance.py)
        assert cle in (lieu.CLE_CODE_POSTAL, lieu.CLE_COMMUNE)


def test_chaque_lien_metier_touche_au_moins_un_metier():
    donnees = charger_donnees()
    morts = []
    for i, ligne in donnees["liens"].iterrows():
        if ligne["poids"] == 0 or ligne["cle_question"] in CLES_TEXTE:
            continue
        score, _, _ = _scores_metiers({ligne["cle_question"]: [ligne["reponse"]]},
                                      {**donnees, "liens": donnees["liens"].loc[[i]]})
        if not score:
            morts.append(f"{ligne['cle_question']} = {ligne['reponse']} -> {ligne['cible']}")
    assert not morts, morts


@pytest.mark.parametrize("q", [q for q in general.QUESTIONS + general.COMPLEMENTS + lieu.QUESTIONS[2:]],
                         ids=lambda q: q["cle"])
def test_les_reponses_des_liens_existent_dans_le_qcm(q):
    """Une faute de frappe dans un CSV ferait une règle jamais déclenchée."""
    options = {normaliser_choix(o) for o in q["options"]}
    for donnees in (charger_donnees(), charger_formations_metier()):
        liens = donnees["liens"]
        reponses = set(liens.loc[liens["cle_question"] == q["cle"], "reponse_norm"])
        assert reponses <= options, reponses - options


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


def test_matiere_difficile_baisse_le_score_avec_une_note():
    donnees = charger_donnees()
    score, _, notes = _scores_metiers({"matieres_difficiles": ["Maths"]}, donnees)
    assert score and all(s < 0 for s in score.values())
    i = next(iter(score))
    assert any(n.startswith("À vérifier : Demande souvent") and "Maths" in n for n in notes[i])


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
