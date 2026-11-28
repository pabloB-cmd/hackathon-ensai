import pandas as pd

from engine.score_metiers import (
    POIDS_CITE, annees, classer, infos_formations, rangs_salaires, salaire_bas,
)

CODES = {"sante": "SIR", "social": "SE", "donnees": "IC"}
TABLE_BONUS_VIDE = pd.DataFrame(columns=["reponse", "domaine", "bonus", "etiquette"])


def metier(id_, nom, domaine="sante", secondaires=(), salaire="", marche=""):
    return {"id_metier": id_, "metier": nom, "domaine_principal": domaine,
            "domaines_secondaires": list(secondaires), "types_formations": [], "salaire": salaire,
            "marcheActuel": marche, "previsionFinEtudes": "", "notes": []}


def infos(nb=0, apprentissage=0, departements=None, filis=(), duree_min=None, filis_duree_min=()):
    return {"nb": nb, "apprentissage": apprentissage, "departements": departements or {},
            "filis": set(filis), "duree_min": duree_min, "filis_duree_min": list(filis_duree_min)}


def lancer(metiers, reponses, scores=None, infos_par_metier=None, rangs=None):
    infos_par_metier = infos_par_metier or {m["id_metier"]: infos() for m in metiers}
    return classer(metiers, reponses, scores or {}, CODES, rangs or {}, infos_par_metier, TABLE_BONUS_VIDE)


def test_salaire_bas_et_annees():
    assert salaire_bas("42 000 € – 52 000 € brut/an (débutant)") == 42000
    assert salaire_bas("30 000 € (collaborateur) – 65 000 €+") == 30000
    assert salaire_bas("Variable (0 € au lancement jusqu'à très élevé)") is None
    assert salaire_bas("") is None
    assert annees("3 ans") == 3 and annees("1 an, puis poursuite en santé ou en licence") is None


def test_sans_reponse_ordre_alphabetique_sans_pourquoi():
    res = lancer([metier("b", "Biologiste"), metier("a", "Aide-soignant")], {})
    assert [r["id_metier"] for r in res] == ["a", "b"]
    assert all(r["pourquoi"] == "" and r["score"] == 0 for r in res)


def test_profil_swipe_social_fait_monter_le_metier_avec_domaine_social():
    res = lancer([metier("a", "Analyste", secondaires=["donnees"]), metier("e", "Éducateur santé", secondaires=["social"])],
                 {}, scores={"S": 1.0, "E": 1.0, "I": 0.0, "C": 0.0, "R": 0.0})
    assert res[0]["id_metier"] == "e"
    assert "Social" in res[0]["pourquoi"]


def test_bien_gagner_sa_vie_fait_monter_le_salaire_le_plus_haut():
    metiers = [metier("a", "A", salaire="20 000 € brut/an"), metier("b", "B", salaire="50 000 € brut/an")]
    rangs = rangs_salaires(pd.DataFrame({"id": ["a", "b"], "salaire": ["20 000 €", "50 000 €"]}))
    res = lancer(metiers, {"ambition_moteur": ["Bien gagner ma vie"]}, rangs=rangs)
    assert res[0]["id_metier"] == "b" and "50 000 €" in res[0]["pourquoi"]


def test_salaire_absent_pas_de_raison_inventee():
    res = lancer([metier("a", "A", salaire="")], {"ambition_moteur": ["Bien gagner ma vie"]})
    assert res[0]["pourquoi"] == "" and res[0]["score"] == 0


def test_alternance_duree_departement():
    m = [metier("a", "A"), metier("b", "B")]
    par = {"a": infos(nb=10, apprentissage=4, departements={"isere": 2}, filis={"BTS"}, duree_min=2,
                      filis_duree_min=["BTS"]),
           "b": infos(nb=5, filis={"Ecole d'Ingénieur"}, duree_min=5, filis_duree_min=["Ecole d'Ingénieur"])}
    rep = {"famille_travailler": "Oui", "ambition_duree": "3 ans", "geo_departement": "Isère"}
    res = lancer(m, rep, infos_par_metier=par)
    a, b = res
    assert a["id_metier"] == "a"
    assert any("4 formations en apprentissage" in r for r in a["raisons"])
    assert any("2 formations dans ton département" in r for r in a["raisons"])
    assert any("2 ans" in r for r in a["raisons"])
    assert b["score"] < 0 and any("plus que tes 3 ans" in n for n in b["notes"])


def test_metier_cite_et_pourquoi_une_seule_ligne():
    res = lancer([metier("a", "Infirmier"), metier("b", "Biologiste")],
                 {"ambition_metiers": "infirmière", "ambition_moteur": ["Aider les autres"]})
    assert res[0]["id_metier"] == "a" and res[0]["score"] >= POIDS_CITE
    assert res[0]["pourquoi"] == "Tu as cité ce métier dans tes ambitions"
    assert len(res[0]["raisons"]) == 2  # cité + « aider les autres » (S dans SIR) ; seule la 1re est affichée
    assert isinstance(res[0]["pourquoi"], str) and "\n" not in res[0]["pourquoi"]


def test_donnees_reelles_infos_data_scientist():
    i = infos_formations(["but_sd", "cpge_mpsi_mp"])
    assert i["nb"] > 0 and i["filis"] == {"BUT", "CPGE"}
    assert i["duree_min"] == 3 and i["filis_duree_min"] == ["BUT"]  # la prépa n'est pas comptée


def test_rangs_salaires_reels():
    metiers = pd.read_csv("data/metiers.csv", dtype=str, keep_default_na=False)
    rangs = rangs_salaires(metiers)
    assert len(rangs) >= 360 and all(0 < r <= 1 for r in rangs.values())
