"""Parcours complet de l'appli avec AppTest (sans navigateur)."""

from pathlib import Path

from streamlit.testing.v1 import AppTest

MAIN = str(Path(__file__).resolve().parent.parent / "app" / "main.py")


def cliquer(at, debut):
    bouton = next(b for b in list(at.button) + list(at.sidebar.button) if b.label.startswith(debut))
    bouton.click().run()


def bouton(at, debut):
    return next(b for b in list(at.button) + list(at.sidebar.button) if b.label.startswith(debut))


def test_accueil_sans_image_puis_commencer():
    at = AppTest.from_file(MAIN, default_timeout=60).run()
    assert not at.exception
    assert at.session_state["ecran"] == "accueil"
    assert len(at.sidebar.button) == 0  # pas de barre latérale sur l'accueil
    textes = " ".join(m.value for m in at.markdown)
    assert "Chemins" in textes and "même si tu ne sais pas encore quoi faire" in textes
    assert "banniere-degrade" in textes  # aucune image dans app/assets → dégradé
    assert textes.count('class="carte-accueil"') == 7
    cliquer(at, "Commencer")
    assert at.session_state["ecran"] == "presentation"
    assert len(at.sidebar.button) == 7  # barre latérale visible dès la présentation
    assert bouton(at, "🧭 Mes pistes").disabled
    assert not at.exception


def test_images_banniere(tmp_path):
    from app.accueil import images_banniere
    assert images_banniere(tmp_path / "absent") == []
    for nom in ["b.png", "a.jpg", "notes.md", "c.webp", "d.jpeg", "e.png"]:
        (tmp_path / nom).write_bytes(b"")
    assert [p.name for p in images_banniere(tmp_path)] == ["a.jpg", "b.png", "c.webp", "d.jpeg"]


def test_ancien_ecran_demarrage_et_pages_bientot():
    at = AppTest.from_file(MAIN, default_timeout=60)
    at.session_state["ecran"] = "demarrage"
    at.run()
    assert at.session_state["ecran"] == "presentation"
    at.session_state["ecran"] = "metiers"
    at.run()
    assert any("Bientôt disponible" in m.value for m in at.markdown)
    cliquer(at, "Fiche métier")
    cliquer(at, "Établissements")
    assert at.session_state["ecran"] == "etablissements"
    # un questionnaire ouvert depuis ici revient ici
    cliquer(at, "⚪ Ressources et contraintes")
    cliquer(at, "Terminer plus tard")
    assert at.session_state["ecran"] == "etablissements"
    assert not at.exception


def test_parcours_resultats_questionnaire_et_opportunites():
    at = AppTest.from_file(MAIN, default_timeout=60).run()
    assert not at.exception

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

    # Barre latérale = menu : Mes pistes + 5 questionnaires + Mes opportunités (désactivé)
    assert at.sidebar.header[0].value == "Affiner mon profil (facultatif)"
    assert len(at.sidebar.button) == 7
    assert bouton(at, "✨ Mes opportunités").disabled

    # Questionnaire « Ressources » : 1re question, Terminer plus tard → commencé
    cliquer(at, "⚪ Ressources et contraintes")
    assert at.session_state["ecran"] == "questionnaire"
    assert at.title[0].value == "Ressources et contraintes"
    assert any("Pourquoi on te demande ça" in c.value for c in at.caption)
    at.radio[0].set_value("Un vrai frein").run()
    assert at.session_state["famille_cout"] == "Un vrai frein"
    cliquer(at, "Terminer plus tard")
    assert at.session_state["ecran"] == "resultat"
    assert at.session_state["sections_profil"]["ressources"] == "commencé"

    # On reprend : la réponse est gardée ; on passe tout le reste jusqu'au résumé
    cliquer(at, "🟡 Ressources et contraintes")
    assert at.radio[0].value == "Un vrai frein"
    cliquer(at, "Suivant")
    while not any("Ce qu'on retient de toi" in m.value for m in at.markdown):
        cliquer(at, "Passer")
        assert not at.exception
    assert at.session_state["sections_profil"]["ressources"] == "terminé"
    assert at.session_state["famille_cout"] == "Un vrai frein"
    assert bouton(at, "🟢 Ressources et contraintes")
    assert not bouton(at, "✨ Mes opportunités").disabled

    # Mes opportunités : bourses déclenchées, raison et « À vérifier »
    cliquer(at, "✨ Mes opportunités")
    assert at.session_state["ecran"] == "opportunites"
    textes = " ".join(m.value for m in at.markdown)
    assert "Bourse sur critères sociaux" in textes
    assert "le coût des études est un vrai frein" in textes
    assert "À VÉRIFIER" in textes and "droit à" not in textes
    assert [h.value for h in at.main.header] == ["💶 Aides financières"]

    cliquer(at, "← Revenir")
    assert at.session_state["ecran"] == "resultat"
    assert not at.exception


def test_questionnaire_interets_ajoute_une_raison_aux_resultats():
    at = AppTest.from_file(MAIN, default_timeout=60)
    at.session_state["ecran"] = "resultat"
    at.session_state["reponses"] = {}
    at.session_state["interets_matieres_aimees"] = ["SVT"]
    at.session_state["interets_matieres_reussies"] = ["SVT"]
    at.run()
    assert not at.exception
    textes = " ".join(m.value for m in at.markdown)
    assert "Santé" in textes and "tu aimes SVT et tu y as de bonnes notes" in textes


def test_chaque_questionnaire_s_ouvre_sans_erreur():
    at = AppTest.from_file(MAIN, default_timeout=60)
    at.session_state["ecran"] = "resultat"
    at.run()
    for titre in ["Intérêts et passions", "Environnement géographique", "Ressources et contraintes",
                  "Personnalité et façon d'apprendre", "Ambitions et objectifs"]:
        cliquer(at, f"⚪ {titre}")
        assert not at.exception
        assert at.title[0].value == titre
        cliquer(at, "Terminer plus tard")
