"""Compatibilité en % (domaines, métiers), établissements les plus proches, formations les plus courantes."""

from pathlib import Path

from streamlit.testing.v1 import AppTest

from engine.compatibilite import SEUIL_AFFICHAGE, domaines_a_afficher, pourcentages
from engine.localisation import (
    DISTANCE_MAX, centres_departements, distance_km, etablissements_proches, nb_etablissements_par_formation,
)
from engine.metiers import etablissements, formations_du_metier
from engine.questionnaires import lieu

MAIN = str(Path(__file__).resolve().parent.parent / "app" / "main.py")
FORMATION = "BTS - Services - Comptabilité et gestion"
LIEU = {"geo_departement": "Ille-et-Vilaine", "geo_ville": "Rennes", "geo_domicile": "Rester chez mes parents",
        "geo_bu": "Peu importe", "geo_rester_parents": "Oui", "geo_autre_region": "Oui",
        "geo_temps_trajet_max": "Plus d'1 h", "geo_equivalent_ailleurs": "Non"}


def test_pourcentages_relatifs():
    assert pourcentages({"a": 4.0, "b": 3.0, "c": 2.0}) == {"a": 100, "b": 50, "c": 0}
    assert pourcentages({"a": 1.0, "b": 1.0}) == {}  # rien ne départage
    assert pourcentages({}) == {}


def test_domaines_3_meilleurs_plus_ceux_au_dessus_du_seuil():
    scores = {"a": 10, "b": 9.8, "c": 2, "d": 1.5, "e": 0}
    assert [k for k, _ in domaines_a_afficher(scores)] == ["a", "b", "c"]  # c et d < 75 % : seuls les 3 1ers
    scores = {"a": 10, "b": 9.8, "c": 9.5, "d": 9, "e": 0}
    affiches = domaines_a_afficher(scores)
    assert [k for k, _ in affiches] == ["a", "b", "c", "d"] and all(p >= SEUIL_AFFICHAGE for _, p in affiches)
    assert domaines_a_afficher({"a": 0, "b": 0}) == []  # sans 👍, pas de piste


def test_distance_et_centres():
    assert round(distance_km((48.1173, -1.6778), (47.2184, -1.5536))) in range(95, 105)  # Rennes-Nantes
    assert "Ille-et-Vilaine" in centres_departements()
    assert DISTANCE_MAX == {"Moins de 30 min": 25, "Jusqu'à 1 h": 60, "Plus d'1 h": None}


def test_dix_etablissements_les_plus_proches_et_filtres():
    lignes = etablissements(FORMATION)
    proches, _ = etablissements_proches(lignes, LIEU)
    assert len(proches) == 10
    distances = [l["distance_km"] for l in proches]
    assert distances == sorted(distances) and distances[0] < 30
    courts, ecartes = etablissements_proches(lignes, {**LIEU, "geo_temps_trajet_max": "Moins de 30 min"})
    assert all(l["distance_km"] <= 25 for l in courts) and ecartes > 0
    region, _ = etablissements_proches(lignes, {**LIEU, "geo_autre_region": "Non"})
    assert {l["region"] for l in region} == {"Bretagne"}


def test_formations_les_plus_courantes():
    nb = nb_etablissements_par_formation()
    assert nb[FORMATION] > 100  # RÉEL : plusieurs centaines d'établissements
    formations = formations_du_metier("expert_comptable")
    noms = [f["formation"] for f in formations]
    assert len(noms) == len(set(noms))  # sans doublons


def test_page_formation_bloc_lieu_et_dix_etablissements():
    at = AppTest.from_file(MAIN, default_timeout=60)
    at.session_state["presentation_finie"] = True
    at.session_state["formation_choisie"] = FORMATION
    at.session_state["ecran"] = "etablissements"
    at.run()
    assert len(at.dataframe) == 0  # sans questionnaire de localisation : pas d'établissements
    assert at.button(key="aller_lieu").label == "Trouver une école près de chez moi"
    for cle, valeur in LIEU.items():  # questionnaire rempli (réponses enregistrées)
        at.session_state[cle] = valeur
    at.run()
    assert not at.exception
    tableau = at.dataframe[0].value
    assert len(tableau) == 10 and "Distance (km)" in tableau.columns
    assert list(tableau["Distance (km)"]) == sorted(tableau["Distance (km)"])


def test_bouton_de_la_barre_laterale():
    at = AppTest.from_file(MAIN, default_timeout=60)
    at.session_state["ecran"] = "resultat"
    at.run()
    assert at.sidebar.button(key="menu_lieu").disabled  # quiz pas fait : grisé
    at.session_state["presentation_finie"] = True
    at.session_state["reponses"] = {str(i): "oui" for i in range(1, 11)}
    at.run()
    at.sidebar.button(key="menu_lieu").click().run()
    assert at.session_state["ecran"] == "lieu" and not at.exception  # aucune formation choisie : bloc seul
    at.session_state["formation_choisie"] = FORMATION
    at.sidebar.button(key="menu_lieu").click().run()
    assert at.session_state["ecran"] == "lieu"  # toujours le questionnaire de localisation


def test_fiche_formation_redigee_par_type():
    import pandas as pd
    df = pd.read_csv(Path(__file__).resolve().parent.parent / "data" / "fiches_formations.csv", dtype=str)
    assert set(df["niveau_rythme"]) <= {"léger", "moyen", "intense"}
    assert all("à vérifier par Axel" in e for e in df["etiquette"])
    at = AppTest.from_file(MAIN, default_timeout=60)
    at.session_state["formation_choisie"] = FORMATION
    at.session_state["ecran"] = "etablissements"
    at.run()
    textes = " ".join(m.value for m in at.markdown)
    for intertitre in ["À quoi ressemble une semaine", "Ce que tu vas apprendre", "Le rythme", "Pour y entrer",
                       "Et après ?"]:
        assert intertitre in textes
    assert "Rythme moyen." in textes and "taux d'accès Parcoursup 2025" in textes
    assert "Volume de travail" not in textes  # plus de grille de petits blocs
    assert [m.label for m in at.metric] == ["Type", "Durée"]
    assert sum("Sources :" in c.value for c in at.caption) == 1  # une seule note de sources (sans localisation)
