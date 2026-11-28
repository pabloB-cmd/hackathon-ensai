"""« Trouver une école près de chez moi » : une question par écran, toutes obligatoires (app/lieu.py)."""

from pathlib import Path

from streamlit.testing.v1 import AppTest

from app.lieu import QUITTER, RESTER, lieu_complet, questions_affichees
from engine.localisation import distance_preremplie, etablissements_proches, villes_du_departement
from engine.metiers import etablissements

MAIN = str(Path(__file__).resolve().parent.parent / "app" / "main.py")


def ecran():
    at = AppTest.from_file(MAIN, default_timeout=60)
    at.session_state["presentation_finie"] = True
    at.session_state["reponses"] = {str(i): "oui" for i in range(1, 11)}
    at.session_state["ecran"] = "lieu"
    return at.run()


def suivant(at):
    return next(b for b in at.button if b.label.startswith("Suivant"))


def test_bloque_avant_le_quiz():
    at = AppTest.from_file(MAIN, default_timeout=60)
    at.session_state["ecran"] = "lieu"
    at.run()
    assert any("Termine le quiz et swipe au moins 10 cartes" in i.value for i in at.info)


def test_une_question_par_ecran_toutes_obligatoires():
    at = ecran()
    assert "Question 1 / 6" in at.get("progress")[0].proto.text and suivant(at).disabled
    assert not any("Passer" in b.label for b in at.button)
    at.selectbox(key="w_lieu_geo_departement").set_value("Ille-et-Vilaine").run()
    suivant(at).click().run()
    ville = at.selectbox(key="w_lieu_geo_ville")
    assert "Rennes" in ville.options and suivant(at).disabled
    ville.set_value("Rennes").run()
    suivant(at).click().run()
    next(b for b in at.button if b.label == QUITTER).click().run()
    suivant(at).click().run()
    assert "logement étudiant (CROUS)" in " ".join(m.value for m in at.markdown)  # question 4 si on part
    assert suivant(at).disabled
    for reponse in ["J'ai besoin d'un logement étudiant (CROUS)", "Jusqu'à 1 h", "Oui", "Non"]:
        next(b for b in at.button if b.label == reponse).click().run()
        suivant(at).click().run()
    assert not at.exception and lieu_complet(at.session_state)
    assert at.session_state["geo_rester_parents"] == "Non"  # clé de Pablo, même valeur qu'avant
    assert at.session_state["geo_distance_max"] == "200 km"  # prérempli : quitter + CROUS


def test_paris_sans_ville_et_logement_seulement_si_on_part():
    cles = [q["cle"] for q in questions_affichees({"geo_departement": "Paris", "geo_domicile": RESTER})]
    assert "geo_ville" not in cles and "geo_logement" not in cles
    assert villes_du_departement("Rhône").count("Lyon") == 1  # arrondissements regroupés


def test_distance_preremplie_et_filtre_bu():
    assert distance_preremplie({"geo_domicile": RESTER, "geo_temps_trajet_max": "Moins de 30 min"}) == "25 km"
    assert distance_preremplie({"geo_domicile": QUITTER, "geo_logement": "J'ai les moyens de louer un logement"}) \
        == "Sans limite"
    lignes = etablissements("Licence - Droit") + etablissements("BTS - Services - Comptabilité et gestion")
    reponses = {"geo_departement": "Ille-et-Vilaine", "geo_ville": "Rennes", "geo_distance_max": "Sans limite"}
    avec_bu, _ = etablissements_proches(lignes, {**reponses, "geo_bu": "Oui"}, n=50)
    assert avec_bu and all(l["type"] in {"Licence", "Licence_Las", "PASS", "BUT"} for l in avec_bu)
    tous, _ = etablissements_proches(lignes, {**reponses, "geo_bu": "Peu importe"}, n=50)
    assert any(l["type"] == "BTS" for l in tous)
