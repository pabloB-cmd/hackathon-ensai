"""« Mes aides financières » : questionnaire court obligatoire, aides probables sans montant (engine/aides.py)."""

import re
from pathlib import Path

from streamlit.testing.v1 import AppTest

from engine.aides import MENTION, QUESTIONS, aides_probables, charger_aides, condition_vraie

MAIN = str(Path(__file__).resolve().parent.parent / "app" / "main.py")
ETUDIANT = {"age": "18 à 20 ans", "statut": "Étudiant", "logement": "En location",
            "distance": "Plus de 250 km", "alternance": "Non"}


def test_pas_de_question_inutile():
    """Chaque question sert au moins à une règle de data/aides.csv (revenus et fratrie retirés)."""
    cles = [cle for cle, _, _ in QUESTIONS]
    assert "revenus" not in cles and "fratrie" not in cles
    conditions = " ".join(charger_aides()["conditions"])
    assert all(f"{cle}=" in conditions or f"{cle}!=" in conditions for cle in cles)


def test_regles_sans_montant_avec_lien_officiel():
    df = charger_aides()
    assert len(df) >= 5 and all(l.startswith("https://") for l in df["lien_simulateur"])
    assert all("à vérifier par Axel" in e for e in df["etiquette"])
    assert not any(re.search(r"\d+\s*€", t) for t in df["explication"])  # aucun montant


def test_conditions():
    assert condition_vraie("statut=Lycéen|Étudiant;alternance=Non", ETUDIANT)
    assert not condition_vraie("alternance=Oui", ETUDIANT)
    assert not condition_vraie("age!=18 à 20 ans", ETUDIANT)
    assert condition_vraie("", {})


def test_aides_probables_etudiant_et_apprenti():
    ids = [a["id"] for a in aides_probables(ETUDIANT)]
    assert {"bourse_crous", "apl_als", "visale", "mes_aides"} <= set(ids) and "permis_apprentis" not in ids
    apprenti = {**ETUDIANT, "statut": "Alternant", "alternance": "Oui", "logement": "Chez mes parents"}
    ids = [a["id"] for a in aides_probables(apprenti)]
    assert "permis_apprentis" in ids and "bourse_crous" not in ids and "apl_als" not in ids


def test_ecran_questions_obligatoires_puis_aides():
    at = AppTest.from_file(MAIN, default_timeout=60)
    at.session_state["presentation_finie"] = True
    at.session_state["ecran"] = "resultat"
    at.run()
    at.sidebar.button(key="menu_opportunites").click().run()
    assert at.session_state["ecran"] == "aides" and at.title[0].value == "Mes aides financières"
    assert any("Réponds à toutes les questions" in i.value for i in at.info)
    for cle, _, options in QUESTIONS:
        at.button(key=f"w_aide_{cle}_{options.index(ETUDIANT[cle])}").click().run()
    assert not at.exception and not at.info
    textes = " ".join(m.value for m in at.markdown)
    assert "Bourse sur critères sociaux (CROUS)" in textes and MENTION.upper() in textes
    assert "Simulateur officiel" in textes
