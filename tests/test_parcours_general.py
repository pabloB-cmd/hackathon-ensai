"""Parcours : quiz de départ (15 questions) → swipe → domaines ≥ 70 % → 10 métiers → 10 formations
→ 10 établissements les plus proches (seulement si le bloc Lieu est complet). Effets mesurés sur les vraies données."""

from functools import lru_cache
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from engine import distance
from engine.metiers import (
    charger_donnees, charger_formations_metier, etablissements, formations_du_metier, metiers_du_domaine,
)
from engine.profil import charger_domaines
from engine.questionnaires import general, lieu, reponses_depuis
from engine.questionnaires.lieu import ajouter_distances, filtrer_etablissements, formations_equivalentes
from engine.questionnaires.personnalite import ENCADRE, PRATIQUE
from engine.score_metiers import classer, infos_formations, rangs_salaires

MAIN = str(Path(__file__).resolve().parent.parent / "app" / "main.py")
DEP = "Ille-et-Vilaine"
LIEU = {"geo_code_postal": "35000", "geo_commune": "Rennes", "geo_rester_parents": lieu.NON,
        "geo_autre_region": lieu.OUI, "geo_temps_trajet_max": "Plus d'1 h", "geo_equivalent_ailleurs": lieu.NON}
FORMATION_TEST = "BTS - Services - Comptabilité et gestion"
FORMATIONS_LIEU = [FORMATION_TEST, "CPGE - ECG"]  # la 2e a des internats (Parcoursup 2025)
METIERS_TEST = ["expert_comptable", "infirmier_ide", "data_scientist", "avocat_affaires", "developpeur_fullstack",
                "assistant_comptable_gestion_administratif"]
# Réponses volontairement neutres : aucun effet attendu sur l'ordre (certaines agissent sur « Mes opportunités »).
NEUTRES = {"Un mélange des deux", "Ça dépend", "Les deux", general.NE_SAIS_PAS, general.COURT_ETUDES,
           general.COUT_OK, general.COUT_NSP, general.NON, general.NSP}


# --- Outils : ordre des métiers, des formations, des établissements ---------------------------

@lru_cache(maxsize=None)
def _contexte():
    donnees = charger_donnees()
    domaines = charger_domaines()
    infos = {i: infos_formations([t for t in str(m["formationIds"]).split("|") if t.strip()])
             for i, m in donnees["metiers"].iterrows()}
    return list(domaines["id"]), dict(zip(domaines["id"], domaines["codes_riasec"])), \
        rangs_salaires(donnees["metiers"]), infos


def ordre_metiers(reponses, domaine):
    _, codes, rangs, infos = _contexte()
    r = reponses_depuis(reponses)
    metiers = metiers_du_domaine(r, domaine)
    return [m["id_metier"] for m in classer(metiers, r, {}, codes, rangs, infos_par_metier=infos)]


def ordre_formations(reponses, id_metier):
    return [f["formation"] for f in formations_du_metier(id_metier, reponses_depuis(reponses))]


def liste_etablissements(reponses, libelle=FORMATION_TEST):
    r = reponses_depuis(reponses)
    gardes, _ = filtrer_etablissements(ajouter_distances(etablissements(libelle, r), r), r)
    return [l["cod_aff_form"] for l in gardes]


def change_metiers(reponses, base=None):
    domaines = _contexte()[0]
    return any(ordre_metiers({**(base or {}), **reponses}, d) != ordre_metiers(base or {}, d) for d in domaines)


def change_formations(reponses, base=None):
    return any(ordre_formations({**(base or {}), **reponses}, m) != ordre_formations(base or {}, m)
               for m in METIERS_TEST)


# --- Chaque question a un effet -----------------------------------------------------------

CAS = [
    ("interets_matieres_aimees", ["Maths"], "metiers"),
    ("matieres_difficiles", ["Maths"], "metiers"),
    ("perso_pratique_theorie", PRATIQUE, "metiers"),
    ("perso_encadrement", ENCADRE, "formations"),
    ("perso_seul_groupe", "En groupe", "metiers"),
    ("qualite_vie", [general.VOYAGES], "metiers"),
    ("ambition_court_terme", general.COURT_ALTERNANCE, "metiers"),
    ("ambition_long_terme", [general.LONG_SALAIRE], "metiers"),
    ("remuneration_rapide", general.REMU_ALTERNANCE, "formations"),
    ("famille_cout", general.COUT_FREIN, "formations"),
    ("famille_boursier", general.OUI, "formations"),
    ("geo_code_postal", "29200", "etablissements"),  # autre département (Finistère), commune hors liste
    ("geo_commune", "Saint-Malo", "etablissements"),
    ("geo_rester_parents", lieu.OUI, "etablissements"),
    ("geo_autre_region", lieu.NON, "etablissements"),
    ("geo_temps_trajet_max", "Moins de 30 min", "etablissements"),
]


def test_chaque_question_est_testee():
    testees = {c for c, _, _ in CAS} | {"geo_equivalent_ailleurs"}
    assert testees == {q["cle"] for q in general.QUESTIONS + general.COMPLEMENTS + lieu.QUESTIONS}


@pytest.mark.parametrize("cle, valeur, cible", CAS, ids=[c for c, _, _ in CAS])
def test_chaque_question_change_un_ordre(cle, valeur, cible):
    if cible == "metiers":
        assert change_metiers({cle: valeur})
    elif cible == "formations":
        assert change_formations({cle: valeur})
    else:
        # Établissements triés par distance : trajet et « chez tes parents » agissent ensemble (rayon en km).
        base = {"geo_temps_trajet_max": {**LIEU, "geo_rester_parents": lieu.OUI},
                "geo_rester_parents": {**LIEU, "geo_temps_trajet_max": "Moins de 30 min"}}.get(cle, LIEU)
        modif = {**base, cle: valeur}
        if cle == "geo_code_postal":
            modif["geo_commune"] = distance.HORS_LISTE
        assert lieu.bloc_complet(modif)
        assert any(liste_etablissements(modif, f) != liste_etablissements(base, f) for f in FORMATIONS_LIEU)


@pytest.mark.parametrize("q", general.QUESTIONS + general.COMPLEMENTS, ids=lambda q: q["cle"])
def test_chaque_reponse_non_neutre_a_un_effet(q):
    sans_effet = []
    for option in q["options"]:
        if option in NEUTRES:
            continue
        reponse = {q["cle"]: [option] if q["type"] == "multi" else option}
        if not (change_metiers(reponse) or change_formations(reponse)):
            sans_effet.append(option)
    assert not sans_effet, sans_effet


# --- Lieu : distance, filtres, équivalences ---------------------------------------------------

def test_code_postal_vers_departement_et_arrondissement():
    assert distance.departement_du_code_postal("35000") == DEP
    assert distance.departement_du_code_postal("20000") == "Corse-du-Sud"
    assert distance.departement_du_code_postal("97400") == "La Réunion"
    assert distance.departement_du_code_postal("3500") is None
    assert distance.erreur_code_postal("abcde") and distance.erreur_code_postal("") is None
    assert distance.commune_proposee("75005") == "Paris 5e Arrondissement"
    assert distance.commune_proposee("69007") == "Lyon 7e Arrondissement"
    assert distance.commune_proposee("13013") == "Marseille 13e Arrondissement"
    assert distance.commune_proposee("35000") is None
    paris = distance.communes_du_departement("Paris")
    assert paris.index("Paris 3e Arrondissement") < paris.index("Paris 10e Arrondissement")
    assert paris[-1] == distance.HORS_LISTE


def test_distance_haversine_et_centres():
    assert distance.haversine((48.8566, 2.3522), (45.764, 4.8357)) == pytest.approx(392, abs=5)  # Paris-Lyon
    rennes, dep = distance.centre(DEP, "Rennes"), distance.centre(DEP, distance.HORS_LISTE)
    assert rennes and dep and rennes != dep
    assert distance.centre(DEP, "Commune inconnue") == dep  # repli : centre du département


def test_etablissements_tries_par_distance():
    r = reponses_depuis(LIEU)
    lignes = ajouter_distances(etablissements(FORMATION_TEST, r), r)
    km = [l["distance_km"] for l in lignes if l["distance_km"] is not None]
    assert km == sorted(km) and km[0] < 20  # un BTS compta à Rennes


def test_trajet_masque_les_etablissements_trop_loin():
    r = reponses_depuis({**LIEU, "geo_rester_parents": lieu.OUI, "geo_temps_trajet_max": "Moins de 30 min"})
    gardes, masques = filtrer_etablissements(ajouter_distances(etablissements(FORMATION_TEST, r), r), r)
    assert masques > 0 and all(l["distance_km"] is None or l["distance_km"] <= 25 for l in gardes)


def test_rien_n_est_masque_sans_etablissement_proche():
    lignes = [{"rang_proximite": 2, "distance_km": 400}, {"rang_proximite": 2, "distance_km": 500}]
    r = reponses_depuis({**LIEU, "geo_rester_parents": lieu.OUI, "geo_temps_trajet_max": "Moins de 30 min"})
    assert filtrer_etablissements(lignes, r) == (lignes, 0)


def _libelle_absent_du_departement(reponses):
    formations = charger_formations_metier()["formations"]
    deps = formations.groupby("LIB_FOR_VOE_INS")["dep_lib"].apply(set)
    for libelle, d in deps.items():
        if DEP not in d and formations_equivalentes(libelle, reponses):
            return libelle
    return None


def test_formations_equivalentes_seulement_avec_oui():
    oui_r = reponses_depuis({**LIEU, "geo_equivalent_ailleurs": lieu.OUI})
    libelle = _libelle_absent_du_departement(oui_r)
    assert libelle
    oui = formations_equivalentes(libelle, oui_r)
    assert 0 < len(oui) <= lieu.NB_EQUIVALENTES
    assert len({e["formation"] for e in oui}) == len(oui) and libelle not in {e["formation"] for e in oui}
    km = [e["distance_km"] for e in oui if e["distance_km"] is not None]
    assert km == sorted(km)
    assert formations_equivalentes(libelle, reponses_depuis(LIEU)) == []  # « Non »
    assert formations_equivalentes(libelle, {"geo_equivalent_ailleurs": lieu.OUI}) == []  # sans lieu
    assert formations_equivalentes(FORMATION_TEST, oui_r) == []  # existe ici


# --- Formations : une ligne par intitulé ------------------------------------------------------

@pytest.mark.parametrize("id_metier", METIERS_TEST)
def test_formations_sans_doublon_avec_nombre_d_etablissements(id_metier):
    formations = formations_du_metier(id_metier, {})
    noms = [f["formation"] for f in formations]
    assert len(noms) == len(set(noms))
    assert all(f["nb_etablissements_metier"] >= 1 for f in formations)


# --- Parcours dans l'appli ------------------------------------------------------------------

def cliquer(at, debut):
    next(b for b in list(at.button) + list(at.sidebar.button) if b.label.startswith(debut)).click().run()
    assert not at.exception, at.exception


def boutons(at, debut):
    return [b for b in at.button if b.label.startswith(debut)]


def progression(at):
    return at.get("progress")[0].proto.text


def jusqu_a_la_question_6():
    at = AppTest.from_file(MAIN, default_timeout=90).run()
    cliquer(at, "Commencer")
    assert progression(at) == "1 / 14"
    at.text_input[0].set_value("Etoile42").run()
    at.pills[0].set_value("17 ans").run()
    cliquer(at, "Continuer")
    cliquer(at, "Lycée général")
    at.pills[0].set_value("Terminale générale").run()
    cliquer(at, "Continuer")
    assert progression(at) == "3 / 15"  # la question « spécialités » s'ajoute
    at.pills[0].set_value(["Brevet (DNB)"]).run()
    cliquer(at, "Continuer")
    at.pills[0].set_value(["Mathématiques", "Physique-chimie"]).run()
    cliquer(at, "Continuer")
    cliquer(at, "Première orientation")
    cliquer(at, "Continuer")
    assert progression(at) == "6 / 15" and at.session_state["ecran"] == "presentation"
    return at


def test_parcours_complet_sans_reponse_facultative_et_sans_lieu():
    at = jusqu_a_la_question_6()
    for _ in range(10):
        cliquer(at, "Passer")
    assert at.session_state["ecran"] == "quiz"
    assert not general.a_repondu(at.session_state)
    for _ in range(12):
        cliquer(at, "👍")
    cliquer(at, "📊 Voir mes résultats")
    cliquer(at, "Voir les métiers de ce domaine")
    assert 0 < len(boutons(at, "Voir la fiche")) <= 10
    at.session_state["metier_choisi"] = "expert_comptable"
    at.session_state["ecran"] = "fiche_metier"
    at.run()
    assert not at.exception
    assert 0 < len([m for m in at.markdown if 'class="titre-carte"' in m.value]) <= 10
    assert not boutons(at, "Voir les établissements")
    assert any("Indique ta localisation pour voir les écoles près de chez toi" in i.value for i in at.info)
    at.session_state["formation_choisie"] = FORMATION_TEST
    at.session_state["ecran"] = "etablissements"
    at.run()
    assert not at.exception and len(at.dataframe) == 0
    assert any("Indique ta localisation" in i.value for i in at.info)


def test_parcours_complet_avec_reponses_et_lieu():
    at = jusqu_a_la_question_6()
    at.pills[0].set_value(["Maths", "Gestion"]).run()  # matières aimées
    cliquer(at, "Continuer")
    cliquer(at, "Passer")  # matières difficiles : « Passer » efface la réponse
    for libelle in ["En pratiquant", "Être suivi·e", "En groupe"]:
        cliquer(at, libelle)
        cliquer(at, "Continuer")
    at.pills[0].set_value([general.EQUILIBRE, general.VOYAGES, general.HORAIRES_FIXES]).run()
    assert at.session_state["qualite_vie"] == [general.EQUILIBRE, general.VOYAGES]  # 2 au maximum
    cliquer(at, "Continuer")
    cliquer(at, "En alternance")
    cliquer(at, "Continuer")
    at.pills[0].set_value([general.LONG_SALAIRE]).run()
    cliquer(at, "Continuer")
    cliquer(at, "Études courtes")
    cliquer(at, "Continuer")
    assert progression(at) == "15 / 15"
    cliquer(at, "Un vrai frein")
    cliquer(at, "Oui")
    cliquer(at, "Lancer le swipe")
    assert at.session_state["ecran"] == "quiz"
    assert at.session_state["interets_matieres_aimees"] == ["Maths", "Gestion"]
    assert at.session_state.get("matieres_difficiles") is None
    assert at.session_state["perso_pratique_theorie"] == PRATIQUE
    assert at.session_state["ambition_court_terme"] == general.COURT_ALTERNANCE
    assert (at.session_state["famille_cout"], at.session_state["famille_boursier"]) == ("Un vrai frein", "Oui")
    assert reponses_depuis(at.session_state)["ambition_duree"] == "2 ans"  # remuneration_rapide

    for _ in range(12):
        cliquer(at, "👍")
    cliquer(at, "📊 Voir mes résultats")
    at.session_state["domaine_choisi"] = "commerce_gestion"
    at.session_state["ecran"] = "metiers"
    at.run()
    pourcentages = [int(m.value.split("<span>")[1].split(" %")[0]) for m in at.markdown
                    if 'class="badge-pourcentage"' in m.value]
    assert 0 < len(pourcentages) <= 10
    cliquer(at, "Voir la fiche")
    assert at.session_state["ecran"] == "fiche_metier"
    at.session_state["metier_choisi"] = "expert_comptable"
    at.run()
    assert [s.value for s in at.subheader][:2] == ["Présentation", "Les détails"]
    # Bloc Lieu : commencé mais incomplet → toujours rien
    at.text_input(key="w_lieu_geo_code_postal").set_value("35000").run()
    assert not boutons(at, "Voir les établissements")
    assert any("Termine le bloc" in w.value for w in at.warning)
    at.selectbox(key="w_lieu_geo_commune").set_value("Rennes").run()
    # Non (chez les parents), Oui (autre région), Plus d'1 h, Non (équivalences)
    for cle in ["geo_rester_parents_1", "geo_autre_region_0", "geo_temps_trajet_max_2",
                "geo_equivalent_ailleurs_1"]:
        next(b for b in at.button if b.key == f"choix_{cle}").click().run()
        assert not at.exception
    assert lieu.bloc_complet(at.session_state)
    assert 0 < len(boutons(at, "Voir les établissements")) <= 10
    boutons(at, "Voir les établissements")[0].click().run()
    assert at.session_state["ecran"] == "etablissements" and not at.exception
    tableau = at.dataframe[0].value
    assert 1 <= len(tableau) <= 10 and "Distance" in tableau.columns


def test_precedent_revient_a_la_question_d_avant_puis_a_l_accueil():
    at = jusqu_a_la_question_6()
    cliquer(at, "← Précédent")
    assert at.session_state["etape"] == "objectif"
    assert [b.label for b in at.button if b.proto.type == "primary" and b.label in
            ("Première orientation", "Me réorienter")] == ["Première orientation"]  # réponse gardée
    at.session_state["etape"] = "pseudo"
    at.run()
    assert at.text_input[0].value == "Etoile42" and at.pills[0].value == "17 ans"
    cliquer(at, "← Précédent")
    assert at.session_state["ecran"] == "accueil"
