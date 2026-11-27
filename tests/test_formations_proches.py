import pytest

from engine.formations_proches import base_metier, formations_proches, metiers_cites

# --- Liens questionnaire -> métiers/formations « à refaire » (data/LISEZMOI_DONNEES.md) :
# les tests sur les vraies données sont mis en attente tant que ces fichiers sont absents.
from pathlib import Path as _Path

FICHIERS_LIENS = ["reponses_vers_centres.csv", "liens_metier_centre.csv",
                  "liens_centre_parcoursup.csv", "regles_questionnaires.csv"]
_MANQUANTS = [f for f in FICHIERS_LIENS
              if not (_Path(__file__).resolve().parent.parent / "data" / f).exists()]
en_attente_des_liens = pytest.mark.skipif(
    bool(_MANQUANTS),
    reason=f"En attente des nouveaux liens questionnaire -> métiers/formations : absents {_MANQUANTS}")

pytestmark = en_attente_des_liens

ARTS = {"interets_loisirs": ["Dessin"], "perso_qualites": ["Créatif·ve"], "interets_matieres_aimees": ["Arts"]}


def test_sans_reponse_ne_plante_pas():
    assert formations_proches({}) == []


def test_centres_interet_donnent_10_formations_avec_raisons():
    res = formations_proches(ARTS)
    assert len(res) == 10
    assert all(r["raisons"] and r["lien_parcoursup"].startswith("https://") for r in res)
    assert "Parcoursup 2025" in res[0]["source"]


def test_base_metier_et_metier_cite():
    assert base_metier("illustrateur/trice") == "illustrateur"
    assert base_metier("chef/fe comptable") == "chef comptable"
    assert "infirmier/ère" in [nom for _, _, nom in metiers_cites("infirmière")]
    assert metiers_cites("Pas encore d'idée") == []


def test_metier_cite_ajoute_un_bonus():
    res = formations_proches({"ambition_metiers": "infirmière"})
    assert res and any("infirmier" in r for r in res[0]["raisons"])
    # Métier sans formation Parcoursup reliée (ex. vétérinaire) : aucune formation, pas d'erreur.
    assert formations_proches({"ambition_metiers": "vétérinaire"}) == []


def test_proximite_passe_avant_a_score_egal():
    rep = {**ARTS, "geo_departement": "Finistère"}
    res = formations_proches(rep, n=30)
    for a, b in zip(res, res[1:]):
        if a["score"] == b["score"]:
            ordre = ["ton département", "ta région", "ailleurs"]
            assert ordre.index(a["proximite"]) <= ordre.index(b["proximite"])


def test_contraintes_ajoutent_sans_exclure():
    base = {c["cod_aff_form"] for c in formations_proches(ARTS, n=10_000)}
    avec = formations_proches({**ARTS, "famille_cout": "Un vrai frein", "famille_travailler": "Oui"}, n=10_000)
    assert {c["cod_aff_form"] for c in avec} == base
    # Pas de test « apprentissage = oui » : aucune formation de formations.csv ne l'est (voir statut).
    prives = [r for r in avec if r["statut"] == "Privés"]
    assert prives and all(any(n.startswith("À vérifier") for n in r["notes"]) for r in prives)


def test_filtre_domaine():
    res = formations_proches(ARTS, domaine="arts_design_communication")
    assert res and all("arts_design_communication" in r["domaines"].split(";") for r in res)
