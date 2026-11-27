"""Parcours complet de l'appli avec AppTest (sans navigateur)."""

from pathlib import Path

from streamlit.testing.v1 import AppTest

MAIN = str(Path(__file__).resolve().parent.parent / "app" / "main.py")


def cliquer(at, debut):
    bouton = next(b for b in list(at.button) + list(at.sidebar.button) if b.label.startswith(debut))
    bouton.click().run()


def test_parcours_resultats_et_barre_laterale():
    at = AppTest.from_file(MAIN, default_timeout=30).run()
    assert not at.exception
    assert len(at.sidebar.button) == 0  # pas de barre latérale avant le quiz

    # Passer directement au quiz puis tout aimer
    at.session_state["ecran"] = "quiz"
    at.run()
    while at.session_state["ecran"] == "quiz":
        cliquer(at, "👍")
    assert not at.exception
    assert at.session_state["ecran"] == "resultat"

    textes = " ".join(m.value for m in at.markdown)
    assert "1er" in textes and "2e" in textes and "3e" in textes
    assert "Pourquoi ce domaine te correspond" in textes
    assert "HYPOTHÈSE" in textes

    # Barre latérale : 5 rubriques, ouvre « Bientôt disponible »
    assert at.sidebar.header[0].value == "Affiner mon profil (facultatif)"
    assert len(at.sidebar.button) == 5
    cliquer(at, "⚪ Environnement géographique")
    assert at.session_state["ecran"] == "bientot"
    assert at.title[0].value == "Environnement géographique"
    assert any("Bientôt disponible" in m.value for m in at.markdown)

    cliquer(at, "← Revenir")
    assert at.session_state["ecran"] == "resultat"
    assert not at.exception
