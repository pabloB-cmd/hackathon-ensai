import pytest

from engine.affiner import criteres_filtrage
from engine.profil import charger_domaines
from engine.questionnaires import QUESTIONNAIRES, general, lieu, reponses_depuis, toutes_les_cles
from engine.questionnaires import ambitions, geographie, interets, personnalite
from engine.questionnaires.commun import CHOIX, LISTE, MULTI, TEXTE

CLES_ATTENDUES = {
    "general": ["interets_matieres_aimees", "matieres_difficiles", "perso_pratique_theorie", "perso_encadrement",
                "perso_seul_groupe", "qualite_vie", "ambition_court_terme", "ambition_long_terme",
                "remuneration_rapide", "famille_cout"],
    "lieu": ["geo_code_postal", "geo_commune", "geo_rester_parents", "geo_autre_region", "geo_temps_trajet_max",
             "geo_equivalent_ailleurs"],
}
VIDES = [{}, None, {cle: None for cle in toutes_les_cles()}, {cle: "" for cle in toutes_les_cles()},
         {cle: [] for cle in toutes_les_cles()}]
LIEU_COMPLET = {"geo_code_postal": "35000", "geo_commune": "Rennes", "geo_rester_parents": "Oui",
                "geo_autre_region": "Non", "geo_temps_trajet_max": "Moins de 30 min",
                "geo_equivalent_ailleurs": "Oui"}


def test_questions_6_a_15_et_bloc_lieu():
    assert list(QUESTIONNAIRES) == ["general", "lieu"]
    assert toutes_les_cles() == CLES_ATTENDUES["general"] + ["famille_boursier"] + CLES_ATTENDUES["lieu"]


@pytest.mark.parametrize("id_q", list(CLES_ATTENDUES))
def test_cles_exactes_et_pourquoi(id_q):
    questions = QUESTIONNAIRES[id_q].QUESTIONS
    assert [q["cle"] for q in questions] == CLES_ATTENDUES[id_q]
    for q in questions:
        assert q["pourquoi"].strip()
        assert q["type"] in (CHOIX, LISTE, MULTI, TEXTE)


@pytest.mark.parametrize("q", general.QUESTIONS + general.COMPLEMENTS, ids=lambda q: q["cle"])
def test_reponses_courtes_sans_doublon(q):
    """3 à 5 choix (matières : liste de 20), libellés affichés courts et tous différents."""
    n = len(q["options"])
    if q["cle"] in ("interets_matieres_aimees", "matieres_difficiles"):
        assert n == 20
    else:
        assert 3 <= n <= 5, q["cle"]
    libelles = [general.libelle(q["cle"], o) for o in q["options"]]
    assert len(set(libelles)) == n
    assert all(len(l) <= 40 for l in libelles), libelles


def test_choix_uniques_et_multiples():
    types = {q["cle"]: (q["type"], q.get("max")) for q in general.QUESTIONS}
    assert types["ambition_court_terme"] == (CHOIX, None)
    assert types["ambition_long_terme"] == types["qualite_vie"] == (MULTI, 2)
    assert types["famille_cout"][0] == CHOIX
    assert general.QUESTIONS[-1]["complement"]["cle"] == "famille_boursier"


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
    assert not lieu.bloc_complet(reponses or {})
    r = reponses_depuis(reponses)
    assert r.get("ambition_duree") is None and r.get("famille_travailler") is None
    assert r.get("geo_departement") is None
    c = criteres_filtrage({}, reponses or {})
    assert c["region"] is None and c["hors_region_ok"] is None
    assert c["privilegier_courtes_alternance"] is False
    assert c["departement"] is None and c["types_favorises"] == []


def test_reponses_depuis_garde_seulement_les_cles_des_questions():
    r = reponses_depuis({"geo_departement": "Ain", "autre": 1})
    assert r["geo_departement"] == "Ain" and "autre" not in r
    assert set(r) == set(toutes_les_cles()) | {"geo_departement"}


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
    assert set(interets.MATIERES) <= set(table["reponse"])  # chaque matière a un bonus
    assert set(table["domaine"]) <= set(charger_domaines()["id"])
    assert (table["etiquette"] == "HYPOTHÈSE").all()
    assert (table["bonus"] > 0).all()


def test_vingt_matieres_avec_emoji():
    assert len(interets.MATIERES) == len(set(interets.MATIERES)) == 20
    assert set(interets.EMOJIS_MATIERES) == set(interets.MATIERES)
    assert interets.libelle_matiere("SES") == "📈 SES / Économie"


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


def test_bloc_lieu_tout_ou_rien():
    """Une fois commencé, toutes les questions sont obligatoires : sinon aucune réponse n'est utilisée."""
    assert lieu.bloc_complet(LIEU_COMPLET)
    r = reponses_depuis(LIEU_COMPLET)
    assert r["geo_departement"] == "Ille-et-Vilaine" and r["geo_rester_parents"] == "Oui"
    for cle in LIEU_COMPLET:
        partiel = {k: v for k, v in LIEU_COMPLET.items() if k != cle}
        assert not lieu.bloc_complet(partiel)
        attendu = [cle, "geo_commune"] if cle == "geo_code_postal" else [cle]  # commune liée au code postal
        assert [q["cle"] for q in lieu.manquantes(partiel)] == attendu
        r = reponses_depuis(partiel)
        assert r["geo_departement"] is None and all(r[c] is None for c in lieu.CLES)
    faux = {**LIEU_COMPLET, "geo_commune": "Brest"}  # pas dans le département du code postal
    assert not lieu.bloc_complet(faux)


def test_rayon_seulement_chez_les_parents():
    assert lieu.rayon_km(LIEU_COMPLET) == 25
    assert lieu.rayon_km({**LIEU_COMPLET, "geo_temps_trajet_max": "Plus d'1 h"}) is None
    assert lieu.rayon_km({**LIEU_COMPLET, "geo_rester_parents": "Non"}) is None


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
