import pytest

from engine.affiner import SECTIONS_PROFIL, criteres_filtrage
from engine.profil import charger_domaines
from engine.questionnaires import QUESTIONNAIRES, reponses_depuis, toutes_les_cles
from engine.questionnaires import ambitions, geographie, interets, personnalite
from engine.questionnaires.commun import CHOIX, LISTE, MULTI

CLES_ATTENDUES = {
    "interets": ["interets_matieres_aimees", "interets_matieres_reussies", "interets_loisirs",
                 "interets_activites", "interets_sujets", "interets_progres"],
    "geographie": ["geo_departement", "geo_type_lieu", "geo_transports", "geo_temps_trajet_max",
                   "geo_infrastructures", "geo_mobilite", "geo_logement"],
    "ressources": ["famille_cout", "famille_boursier", "famille_travailler", "famille_etudes_sup",
                   "famille_aide_demarches", "famille_equipement", "famille_prioritaire"],
    "personnalite": ["perso_pratique_theorie", "perso_encadrement", "perso_seul_groupe", "perso_social",
                     "perso_rythme", "perso_organisation", "perso_travail", "perso_qualites"],
    "ambitions": ["ambition_metiers", "ambition_duree", "ambition_moteur", "ambition_court_terme",
                  "ambition_long_terme", "ambition_inquietude"],
}
VIDES = [{}, None, {cle: None for cle in toutes_les_cles()}, {cle: "" for cle in toutes_les_cles()},
         {cle: [] for cle in toutes_les_cles()}]


def test_cinq_questionnaires_dans_l_ordre_de_la_barre_laterale():
    assert list(QUESTIONNAIRES) == list(SECTIONS_PROFIL)
    for id_q, module in QUESTIONNAIRES.items():
        assert module.TITRE == SECTIONS_PROFIL[id_q]


@pytest.mark.parametrize("id_q", list(CLES_ATTENDUES))
def test_cles_exactes_et_pourquoi(id_q):
    questions = QUESTIONNAIRES[id_q].QUESTIONS
    assert [q["cle"] for q in questions] == CLES_ATTENDUES[id_q]
    for q in questions:
        assert q["pourquoi"].strip()
        if q["type"] in (CHOIX, LISTE, MULTI):
            assert len(q["options"]) >= 2


def test_aucune_question_interdite():
    textes = " ".join(q["texte"].lower() for m in QUESTIONNAIRES.values() for q in m.QUESTIONS)
    for mot in ["nom", "prénom", "adresse", "revenu", "salaire", "€"]:
        assert f" {mot} " not in f" {textes} "


@pytest.mark.parametrize("id_q", list(QUESTIONNAIRES))
@pytest.mark.parametrize("reponses", VIDES)
def test_questionnaire_vide_ne_plante_pas(id_q, reponses):
    resume = QUESTIONNAIRES[id_q].resume(reponses)
    assert resume["retient"] and resume["change"]


@pytest.mark.parametrize("reponses", VIDES)
def test_vide_aucun_bonus_ni_filtre(reponses):
    assert interets.bonus_domaines(reponses, interets.charger_bonus()) == {}
    assert personnalite.types_favorises(reponses) == []
    assert ambitions.duree_max(reponses) is None
    assert ambitions.metiers_cites(reponses) == []
    c = criteres_filtrage({}, reponses or {})
    assert c["region"] is None and c["hors_region_ok"] is None
    assert c["privilegier_courtes_alternance"] is False
    assert c["departement"] is None and c["types_favorises"] == []


def test_reponses_depuis_garde_seulement_les_cles_des_questionnaires():
    r = reponses_depuis({"geo_departement": "Ain", "autre": 1})
    assert r["geo_departement"] == "Ain" and "autre" not in r and len(r) == len(toutes_les_cles())


# --- Questionnaire 1 : bonus -------------------------------------------------------------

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


# --- Questionnaire 2 : géographie --------------------------------------------------------

def test_departements_et_regions_parcoursup():
    deps = geographie.departements()
    assert "Ain" in deps and len(deps) == len(set(deps)) > 90
    assert geographie.region_du_departement("Ain") == "Auvergne-Rhône-Alpes"
    assert geographie.region_du_departement("Inconnu") is None
    assert geographie.region_du_departement(None) is None


def test_je_ne_sais_pas_calcule_les_formations_proches():
    r = geographie.resume({"geo_departement": "Ain", "geo_infrastructures": ["Je ne sais pas"]})
    assert any("Parcoursup 2025 recense" in ligne and "RÉEL" in ligne for ligne in r["change"])
    assert geographie.formations_du_departement("Ain")


def test_criteres_avec_geographie_et_ambitions():
    c = criteres_filtrage({}, {"geo_departement": "Ain", "geo_mobilite": "Mon département",
                               "geo_logement": "Oui, avec une aide", "ambition_duree": "2 ans",
                               "perso_pratique_theorie": personnalite.PRATIQUE})
    assert c["region"] == "Auvergne-Rhône-Alpes" and c["departement"] == "Ain"
    assert c["hors_region_ok"] is False and c["logement_possible"] is True
    assert c["duree_max_annees"] == 2 and c["privilegier_courtes_alternance"] is True
    assert c["types_favorises"] == ["BTS", "BUT"]


def test_ancien_questionnaire_reste_prioritaire():
    c = criteres_filtrage({"region": "Bretagne", "mobilite": "Oui"},
                          {"geo_departement": "Ain", "geo_mobilite": "Mon département"})
    assert c["region"] == "Bretagne" and c["hors_region_ok"] is True


# --- Questionnaires 4 et 5 ---------------------------------------------------------------

def test_personnalite_types_et_conseils():
    assert personnalite.types_favorises({"perso_pratique_theorie": personnalite.THEORIE,
                                         "perso_encadrement": personnalite.AUTONOME}) == ["Licence", "CPGE"]
    conseils = personnalite.conseils({"perso_social": personnalite.SOCIAL_RESERVE,
                                      "perso_rythme": personnalite.RYTHME_LENT})
    assert any("petites promotions" in c for c in conseils)
    assert any("tutorat" in c.lower() for c in conseils)
    assert any("pas un test psychologique" in ligne for ligne in personnalite.resume({})["retient"])


def test_ambitions_metiers_et_duree():
    r = {"ambition_metiers": "infirmier, vétérinaire ou pilote", "ambition_duree": "5 ans"}
    assert ambitions.metiers_cites(r) == ["infirmier", "vétérinaire", "pilote"]
    assert ambitions.duree_max(r) == 5
    assert ambitions.metiers_cites({"ambition_metiers": ambitions.PAS_IDEE}) == []
    assert ambitions.formations_citant("infirmier") > 0
    assert ambitions.formations_citant("") == 0
