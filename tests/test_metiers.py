import pandas as pd
import pandas.testing  # noqa: F401  (pandas importé pour les petits tableaux d'exemple)

import engine.metiers as m
from engine.metiers import (
    DUREE_NON_RENSEIGNEE,
    INFO_NON_DISPONIBLE,
    charger_donnees,
    condition_vraie,
    duree_max,
    metiers_cites,
    metiers_proches,
    normaliser_choix,
    preparer_donnees,
    source_metiers,
)

SOURCE = "Onisep, Idéo-Fiches métiers, MAJ octobre 2026 (data.gouv.fr)"


def _lien(cle, reponse, type_lien, cible, condition, poids, explication):
    return {"cle_question": cle, "reponse": reponse, "type_lien": type_lien, "cible": cible,
            "condition": condition, "poids": str(poids), "explication_affichee": explication,
            "statut": "HYPOTHÈSE"}


def _metier(id_, nom, domaine, duree, centres, riasec="", contact="non", formations=""):
    """Colonnes de metiers.csv + colonnes facultatives (absentes du vrai fichier) pour tester la méthode."""
    return {"id": id_, "nom": nom, "domainId": domaine, "secondaryDomainIds": "", "formationIds": "",
            "salaire": "", "description": f"desc {nom}", "marcheActuel": "", "previsionFinEtudes": "",
            "ambition_duree": duree, "centres_interet": centres, "riasec_rome": riasec,
            "contact_public": contact, "formations_parcoursup": formations, "source": SOURCE}


DONNEES = preparer_donnees(
    pd.DataFrame([
        _lien("interets_loisirs", "Dessin", "centre_interet", "j'aime dessiner",
              "contenu dans centres_interet", 1, "Dessin → j'aime dessiner"),
        _lien("interets_matieres_aimees", "Maths", "centre_interet", "j'aime manier les chiffres",
              "contenu dans centres_interet", 1, "Maths → j'aime manier les chiffres"),
        _lien("perso_qualites", "Créatif·ve", "colonne_metier", "riasec_rome", "contient A", 1, "Métier créatif"),
        _lien("perso_social", "Timide", "colonne_metier", "contact_public", "égal à oui", 0,
              "[vigilance] Beaucoup de contact avec le public"),
        _lien("ambition_metiers", "(texte libre)", "colonne_metier", "metier",
              "contient un mot du texte (sans accents ni majuscules)", 4, "Tu as cité ce métier"),
    ]),
    pd.DataFrame([
        _metier("M1", "illustrateur/trice", "arts_design_communication", "3 ans", "j'aime dessiner", "A;R", "oui"),
        _metier("M2", "comptable", "commerce_gestion", "5 ans", "j'aime manier les chiffres", "C"),
        _metier("M3", "dessinateur/trice", "arts_design_communication", "", "j'aime dessiner | j'aime bouger"),
        _metier("M4", "autre", "sante", "2 ans", "j'aime dessiner les plans"),  # centre différent
    ]),
)


def noms(res):
    return [r["metier"] for r in res]


def test_sans_reponse_ne_plante_pas():
    assert metiers_proches({}, donnees=DONNEES) == []
    assert duree_max({}) is None


def test_score_centres_et_colonne_avec_raisons():
    res = metiers_proches({"interets_loisirs": "Dessin", "perso_qualites": ["Créatif·ve"]}, donnees=DONNEES)
    assert noms(res) == ["illustrateur/trice", "dessinateur/trice"]  # M4 : « dessiner les plans » ≠ « dessiner »
    assert res[0]["score"] == 2
    assert res[0]["raisons"] == ["Dessin → j'aime dessiner", "Métier créatif"]
    assert res[0]["source"] == SOURCE


def test_lien_de_poids_zero_donne_une_note_sans_score():
    res = metiers_proches({"interets_loisirs": "Dessin", "perso_social": "Timide"}, donnees=DONNEES)
    illu = next(r for r in res if r["id_metier"] == "M1")
    assert illu["score"] == 1 and illu["notes"] == ["À vérifier : Beaucoup de contact avec le public"]
    assert metiers_proches({"perso_social": "Timide"}, donnees=DONNEES) == []


def test_metier_cite_au_feminin():
    res = metiers_proches({"ambition_metiers": "illustratrice"}, donnees=DONNEES)
    assert noms(res) == ["illustrateur/trice"] and res[0]["score"] == 4


def test_filtre_domaine_principal():
    rep = {"interets_loisirs": ["Dessin"], "interets_matieres_aimees": ["Maths"]}
    assert noms(metiers_proches(rep, domaine="commerce_gestion", donnees=DONNEES)) == ["comptable"]


def test_filtre_duree_garde_les_durees_vides():
    rep = {"interets_loisirs": ["Dessin"], "interets_matieres_aimees": ["Maths"], "ambition_duree": "3 ans"}
    res = {r["metier"]: r for r in metiers_proches(rep, donnees=DONNEES)}
    assert set(res) == {"illustrateur/trice", "dessinateur/trice"}
    assert res["dessinateur/trice"]["duree"] == DUREE_NON_RENSEIGNEE


def test_duree_plus_et_je_ne_sais_pas():
    assert duree_max({"ambition_duree": "Plus"}) == 99
    assert duree_max({"ambition_duree": "Je ne sais pas"}) is None
    assert duree_max({"ambition_duree": "3 ans"}) == 3


def test_normalisation():
    assert normaliser_choix("Informatique / NSI") == normaliser_choix("informatique/NSI")
    assert normaliser_choix("Curieux·se") == normaliser_choix("curieux")
    assert normaliser_choix("Être très encadré·e (petites classes, suivi)") == \
        normaliser_choix("être très encadré (petites classes, suivi)")
    assert normaliser_choix("À l’aise") == "a l'aise"


def test_conditions_colonne_metier():
    assert condition_vraie("égal à Oui", "Oui") and not condition_vraie("égal à Oui", "Non")
    assert condition_vraie("contient I", "R;I") and not condition_vraie("contient I", "R;C")
    assert condition_vraie("non vide", "x") and not condition_vraie("non vide", "")
    cond = "commence par « Emploi stratégique » ou égal à « Emploi Vert »"
    assert condition_vraie(cond, "Emploi stratégique pour la Transition écologique")
    assert condition_vraie(cond, "Emploi Vert") and not condition_vraie(cond, "Emploi Brun")


# --- Vraies données -------------------------------------------------------------------------

SANS_LIEN = {"Autre", "Aucune"}  # choix volontairement non reliés


def test_chaque_choix_code_a_un_lien():
    from engine.questionnaires import ambitions, interets, personnalite
    opts = {q["cle"]: q["options"] for mod in (interets, personnalite, ambitions) for q in mod.QUESTIONS}
    liens = charger_donnees()["liens"]
    couverts = set(zip(liens.cle_question, liens.reponse_norm))
    cles = ["interets_matieres_aimees", "interets_matieres_reussies", "interets_loisirs",
            "interets_activites", "ambition_moteur", "perso_qualites"]
    manquants = [(c, o) for c in cles for o in opts[c]
                 if o not in SANS_LIEN and (c, normaliser_choix(o)) not in couverts]
    assert manquants == []


def test_vrais_choix_metier_cite_et_colonnes_deduites():
    """metiers.csv : centres d'intérêt et durée déduits par scripts/enrichir_metiers.py (HYPOTHÈSE)."""
    rep = {"interets_loisirs": ["Dessin"], "ambition_metiers": "infirmière", "ambition_duree": "3 ans"}
    res = metiers_proches(rep)
    assert "infirmier_ide" in [r["id_metier"] for r in res]
    for r in res:
        assert r["raisons"]
        assert r["lien_onisep"] == ""
    assert metiers_proches({"interets_loisirs": ["Dessin"]})  # liens centres d'intérêt actifs
    assert source_metiers() == f"Source : {INFO_NON_DISPONIBLE}"  # pas de colonne source


def test_lien_vers_colonne_absente_ne_trouve_aucun_metier():
    """Une règle qui vise une colonne absente ne s'applique à personne (rien d'inventé)."""
    donnees = charger_donnees()
    liens = donnees["liens"].copy()
    liens.loc[liens["cible"] == "emploi_cadre", "cible"] = "colonne_inexistante"
    res = metiers_proches({"ambition_moteur": "Bien gagner ma vie"}, n=10_000, donnees={**donnees, "liens": liens})
    assert not [r for r in res if "Métier de niveau cadre" in r["raisons"]]


def test_metiers_cites_vraies_donnees():
    assert "infirmier_ide" in [i for _, i, _ in metiers_cites("infirmière")]
    assert "illustrateur_concept_artist" in [i for _, i, _ in metiers_cites("illustratrice")]
    assert metiers_cites("Pas encore d'idée") == []


def test_normaliser_code():
    assert m.normaliser_code(" 2519.0 ") == "2519"
    assert m.normaliser_code("25320") == "25320"
    assert m.normaliser_code(2519) == "2519"


def test_metiers_relies_aux_formations_vraies_donnees():
    """metiers.csv donne des TYPES de formation (formationIds), pas des cod_aff_form Parcoursup."""
    import pytest
    if m.fichiers_manquants(m.FICHIERS_METIERS + m.FICHIERS_FORMATIONS_METIER):
        pytest.skip("fichiers de data/ absents")
    metiers = charger_donnees()["metiers"]
    assert len(metiers) == 370 and metiers.index.is_unique
    assert (metiers["formationIds"].str.strip() != "").all()  # chaque métier a au moins un type
    fiche = m.fiche_metier("data_scientist")
    assert "but_sd" in fiche["types_formations"]
    # Pas de codes Parcoursup dans metiers.csv : les formations viennent de data/types_formations.csv.
    assert fiche["formations_parcoursup"] == []
    libelles = {f["formation"] for f in m.formations_du_metier("data_scientist")}
    assert "BUT - Science des données" in libelles and "CPGE - MPSI" in libelles


def test_domaines_des_metiers_existent_dans_domaines_csv():
    from engine.profil import charger_domaines
    ids = set(charger_domaines()["id"])
    metiers = charger_donnees()["metiers"]
    assert set(metiers["domainId"]) <= ids
    assert set().union(*metiers["_secondaires"]) <= ids
    assert ids <= set(metiers["domainId"])  # chaque domaine a au moins un métier


def test_fichiers_absents_liste_vide(monkeypatch):
    import engine.formations_proches as fp
    monkeypatch.setattr(m, "fichiers_manquants", lambda noms, dossier=None: list(noms))
    monkeypatch.setattr(fp, "fichiers_manquants", m.fichiers_manquants)
    rep = {"interets_loisirs": ["Dessin"], "ambition_metiers": "infirmière"}
    assert m.metiers_proches(rep) == [] and fp.formations_proches(rep) == []
    assert m.metiers_cites("infirmière") == []
    assert m.message_metiers() == fp.message_formations() == INFO_NON_DISPONIBLE
    assert m.source_metiers() == f"Source : {INFO_NON_DISPONIBLE}"
