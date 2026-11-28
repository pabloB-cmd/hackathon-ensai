import pytest

from engine.affiner import criteres_filtrage
from engine.profil import charger_domaines
from engine.questionnaires import QUESTIONNAIRES, general, lieu, reponses_depuis, toutes_les_cles
from engine.questionnaires import ambitions, geographie, interets, personnalite
from engine.questionnaires.commun import CHOIX, LISTE, MULTI

CLES_ATTENDUES = {
    "general": ["interets_matieres_aimees", "matieres_difficiles", "perso_pratique_theorie", "perso_encadrement",
                "perso_seul_groupe", "qualite_vie", "ambition_court_terme", "ambition_long_terme",
                "remuneration_rapide"],
    "lieu": ["geo_departement", "geo_rester_parents", "geo_autre_region", "geo_temps_trajet_max",
             "geo_equivalent_ailleurs"],
}
VIDES = [{}, None, {cle: None for cle in toutes_les_cles()}, {cle: "" for cle in toutes_les_cles()},
         {cle: [] for cle in toutes_les_cles()}]


def test_qcm_general_et_bloc_lieu():
    assert list(QUESTIONNAIRES) == ["general", "lieu"]


@pytest.mark.parametrize("id_q", list(CLES_ATTENDUES))
def test_cles_exactes_et_pourquoi(id_q):
    questions = QUESTIONNAIRES[id_q].QUESTIONS
    assert [q["cle"] for q in questions] == CLES_ATTENDUES[id_q]
    for q in questions:
        assert q["pourquoi"].strip()
        assert q["type"] in (CHOIX, LISTE, MULTI)  # plus aucun texte libre
        assert len(q["options"]) >= 2


def test_court_et_long_terme_en_choix_multiples():
    types = {q["cle"]: q["type"] for q in general.QUESTIONS}
    assert types["ambition_court_terme"] == types["ambition_long_terme"] == MULTI


def test_aucune_question_interdite():
    textes = " ".join(q["texte"].lower() for m in QUESTIONNAIRES.values() for q in m.QUESTIONS)
    for mot in ["nom", "prénom", "adresse", "revenu", "salaire", "€"]:
        assert f" {mot} " not in f" {textes} "


@pytest.mark.parametrize("reponses", VIDES)
def test_vide_aucun_bonus_ni_filtre(reponses):
    assert interets.bonus_domaines(reponses, interets.charger_bonus()) == {}
    assert personnalite.types_favorises(reponses) == []
    assert ambitions.duree_max(reponses) is None
    assert ambitions.metiers_cites(reponses) == []
    assert not general.a_repondu(reponses or {})
    assert not lieu.lieu_rempli(reponses or {})
    r = reponses_depuis(reponses)
    assert r.get("ambition_duree") is None and r.get("famille_travailler") is None
    c = criteres_filtrage({}, reponses or {})
    assert c["region"] is None and c["hors_region_ok"] is None
    assert c["privilegier_courtes_alternance"] is False
    assert c["departement"] is None and c["types_favorises"] == []


def test_reponses_depuis_garde_seulement_les_cles_des_questions():
    r = reponses_depuis({"geo_departement": "Ain", "autre": 1})
    assert r["geo_departement"] == "Ain" and "autre" not in r and len(r) == len(toutes_les_cles())


@pytest.mark.parametrize("choix, attendu", [
    (general.REMU_COURTES, {"ambition_duree": "2 ans"}),
    (general.REMU_ALTERNANCE, {"famille_travailler": "Oui"}),
    (general.REMU_LONGUES, {"ambition_duree": "5 ans"}),
    (general.NE_SAIS_PAS, {}),
])
def test_remuneration_rapide_remplit_les_cles_du_moteur(choix, attendu):
    r = reponses_depuis({"remuneration_rapide": choix})
    for cle, valeur in attendu.items():
        assert r[cle] == valeur
    if not attendu:
        assert "ambition_duree" not in r and "famille_travailler" not in r


# --- Matières : bonus de domaine -----------------------------------------------------------

def test_bonus_profil_csv_valide():
    table = interets.charger_bonus()
    options = set(interets.MATIERES) | set(interets.LOISIRS) | set(interets.ACTIVITES)
    assert set(table["reponse"]) <= options
    assert set(table["domaine"]) <= set(charger_domaines()["id"])
    assert (table["etiquette"] == "HYPOTHÈSE").all()
    assert (table["bonus"] > 0).all()


def test_matiere_aimee_et_reussie_compte_plus():
    table = interets.charger_bonus()
    aimee = interets.bonus_domaines({"interets_matieres_aimees": ["SVT"]}, table)["sante"]["bonus"]
    les_deux = interets.bonus_domaines({"interets_matieres_aimees": ["SVT"],
                                        "interets_matieres_reussies": ["SVT"]}, table)["sante"]["bonus"]
    reussie = interets.bonus_domaines({"interets_matieres_reussies": ["SVT"]}, table)["sante"]["bonus"]
    assert les_deux > aimee > reussie > 0


def test_bonus_plafonne_et_raisons():
    table = interets.charger_bonus()
    tout = interets.bonus_domaines({"interets_matieres_aimees": interets.MATIERES,
                                    "interets_matieres_reussies": interets.MATIERES,
                                    "interets_loisirs": interets.LOISIRS,
                                    "interets_activites": interets.ACTIVITES}, table)
    assert all(v["bonus"] <= interets.BONUS_MAX for v in tout.values())
    sante = interets.bonus_domaines({"interets_matieres_aimees": ["SVT"],
                                     "interets_activites": ["Bénévolat"]}, table)["sante"]
    assert "SVT" in sante["raisons"][0] and "bénévolat" in sante["raisons"][0]


# --- Lieu ----------------------------------------------------------------------------------

def test_departements_et_regions_parcoursup():
    deps = geographie.departements()
    assert "Ain" in deps and len(deps) == len(set(deps)) > 90
    assert geographie.region_du_departement("Ain") == "Auvergne-Rhône-Alpes"
    assert geographie.region_du_departement("Inconnu") is None
    assert geographie.region_du_departement(None) is None


def test_phrase_du_departement_reelle():
    phrase = geographie.phrase_departement("Ain")
    assert "Parcoursup 2025 recense" in phrase and "RÉEL" in phrase
    assert geographie.phrase_departement(None) == ""


def test_lieu_rempli_avec_le_departement_seulement():
    assert lieu.lieu_rempli({"geo_departement": "Ain"})
    assert not lieu.lieu_rempli({"geo_rester_parents": "Oui", "geo_autre_region": "Non"})


def test_criteres_avec_geographie_et_ambitions():
    c = criteres_filtrage({}, {"geo_departement": "Ain", "geo_mobilite": "Mon département",
                               "geo_logement": "Oui, avec une aide", "ambition_duree": "2 ans",
                               "perso_pratique_theorie": personnalite.PRATIQUE})
    assert c["region"] == "Auvergne-Rhône-Alpes" and c["departement"] == "Ain"
    assert c["hors_region_ok"] is False and c["logement_possible"] is True
    assert c["duree_max_annees"] == 2 and c["privilegier_courtes_alternance"] is True
    assert c["types_favorises"] == ["BTS", "BUT"]


def test_personnalite_types():
    assert personnalite.types_favorises({"perso_pratique_theorie": personnalite.THEORIE,
                                         "perso_encadrement": personnalite.AUTONOME}) == ["Licence", "CPGE"]


def test_ambitions_metiers_et_duree():
    r = {"ambition_metiers": "infirmier, vétérinaire ou pilote", "ambition_duree": "5 ans"}
    assert ambitions.metiers_cites(r) == ["infirmier", "vétérinaire", "pilote"]
    assert ambitions.duree_max(r) == 5
    assert ambitions.metiers_cites({"ambition_metiers": ambitions.PAS_IDEE}) == []
