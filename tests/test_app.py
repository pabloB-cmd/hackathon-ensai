"""Parcours complet de l'appli avec AppTest (sans navigateur)."""

from pathlib import Path

from streamlit.testing.v1 import AppTest

MAIN = str(Path(__file__).resolve().parent.parent / "app" / "main.py")


def cliquer(at, debut):
    bouton = next(b for b in list(at.button) + list(at.sidebar.button) if b.label.startswith(debut))
    bouton.click().run()


def bouton(at, debut):
    return next(b for b in list(at.button) + list(at.sidebar.button) if b.label.startswith(debut))


def debloquer(at):
    """Présentation finie + 10 cartes répondues → menu latéral déverrouillé."""
    at.session_state["presentation_finie"] = True
    at.session_state["reponses"] = {str(i): "non" for i in range(1, 11)}


def quiz_apres_presentation():
    at = AppTest.from_file(MAIN, default_timeout=60)
    at.session_state["ecran"] = "quiz"
    at.session_state["presentation_finie"] = True
    return at.run()


def textes(at):
    return " ".join(m.value for m in list(at.markdown) + list(at.caption) + list(at.warning))


def boutons_menu(at):
    return [b for b in at.sidebar.button if b.label != "🧭 Mes pistes"]


def test_zero_carte_voir_mes_resultats():
    at = quiz_apres_presentation()
    assert not at.exception
    assert "0 / 100" in at.get("progress")[0].proto.text
    cliquer(at, "📊 Voir mes résultats")
    assert not at.exception
    assert at.session_state["ecran"] == "resultat"
    assert "Résultats peu fiables" in at.warning[0].value
    assert bouton(at, "← Continuer à swiper (0 / 100)")


def test_une_carte_puis_resultats_puis_retour_au_swipe():
    at = quiz_apres_presentation()
    cliquer(at, "👍")
    assert "1 / 100" in at.get("progress")[0].proto.text
    assert "Résultats peu fiables" in textes(at)
    cliquer(at, "📊 Voir mes résultats")
    assert not at.exception
    assert any("Résultats peu fiables" in w.value for w in at.warning)
    avant = " ".join(m.value for m in at.markdown)
    # retour au swipe : on reprend à la 2e carte, puis les résultats sont recalculés
    cliquer(at, "← Continuer à swiper")
    assert at.session_state["ecran"] == "quiz"
    assert "1 / 100" in at.get("progress")[0].proto.text
    for _ in range(12):
        cliquer(at, "👍")
    cliquer(at, "📊 Voir mes résultats")
    assert not at.exception
    assert not any("Résultats peu fiables" in w.value for w in at.warning)
    assert " ".join(m.value for m in at.markdown) != avant
    assert len(at.session_state["reponses"]) == 13


def test_100_cartes_puis_resultats():
    at = quiz_apres_presentation()
    while at.session_state["ecran"] == "quiz":
        cliquer(at, "👍")
        assert not at.exception
    assert at.session_state["ecran"] == "resultat"
    assert len(at.session_state["reponses"]) == 100
    t = " ".join(m.value for m in at.markdown)
    assert "1er" in t and "2e" in t and "3e" in t
    assert not any("Résultats peu fiables" in w.value for w in at.warning)
    assert not any(b.label.startswith("← Continuer à swiper") for b in at.button)


def menu_verrouille(at):
    menu = boutons_menu(at)
    return len(menu) == 6 and all(b.disabled and b.label.startswith("🔒") for b in menu)


def test_barre_laterale_verrouillee_avant_10_cartes():
    at = quiz_apres_presentation()
    for _ in range(9):
        cliquer(at, "👎")
    assert menu_verrouille(at)
    assert any("swipe au moins 10 cartes pour débloquer" in c.value for c in at.sidebar.caption)
    cliquer(at, "👍")  # 10e carte
    menu = boutons_menu(at)
    assert all(not b.label.startswith("🔒") for b in menu)
    assert all(not b.disabled for b in menu if not b.label.startswith("✨"))
    assert bouton(at, "✨ Mes opportunités").disabled  # toujours : aucun questionnaire terminé


def test_je_ne_sais_pas_vaut_une_demi_carte_pour_debloquer():
    at = quiz_apres_presentation()
    for _ in range(8):
        cliquer(at, "👍")
    for _ in range(3):
        cliquer(at, "⏭")
    assert menu_verrouille(at)  # 8 + 3 × 0,5 = 9,5
    assert "Résultats peu fiables" in textes(at)
    cliquer(at, "⏭")  # 8 + 4 × 0,5 = 10
    assert not menu_verrouille(at)
    assert "Résultats peu fiables" not in textes(at)


def test_que_des_je_ne_sais_pas_aucune_piste():
    at = quiz_apres_presentation()
    for _ in range(20):
        cliquer(at, "⏭")
    assert not menu_verrouille(at)  # 20 × 0,5 = 10
    cliquer(at, "📊 Voir mes résultats")
    assert not at.exception
    assert any("aucun 👍" in w.value for w in at.warning)


def test_barre_laterale_verrouillee_sans_presentation():
    at = AppTest.from_file(MAIN, default_timeout=60)
    at.session_state["ecran"] = "resultat"
    at.session_state["reponses"] = {str(i): "oui" for i in range(1, 21)}
    at.run()
    assert all(b.disabled for b in boutons_menu(at))
    # un écran du menu ouvert alors que c'est verrouillé → retour aux pistes
    at.session_state["ecran"] = "opportunites"
    at.run()
    assert at.session_state["ecran"] == "resultat"


def test_accueil_sans_image_puis_commencer():
    at = AppTest.from_file(MAIN, default_timeout=60).run()
    assert not at.exception
    assert at.session_state["ecran"] == "accueil"
    assert len(at.sidebar.button) == 0  # pas de barre latérale sur l'accueil
    textes = " ".join(m.value for m in at.markdown)
    assert "Chemins" in textes and "même si tu ne sais pas encore quoi faire" in textes
    assert "Trouve ta voie, même si tu ne sais pas encore quoi faire" in textes  # bandeau
    assert len(at.get("imgs")) == 0  # aucune image dans app/assets → pas de bannière d'images
    assert textes.count('class="carte-accueil') == 14  # Bento Grid : tous les domaines de domaines.csv
    assert "Comment ça marche" in textes and "14 252 formations" in textes  # RÉEL : formations.csv
    assert "HYPOTHÈSE" in textes  # « 5 min » est une estimation de l'équipe
    cliquer(at, "Commencer")
    assert at.session_state["ecran"] == "presentation"
    assert len(at.sidebar.button) == 7  # barre latérale visible dès la présentation
    assert bouton(at, "🧭 Mes pistes").disabled
    assert not at.exception


def test_quiz_de_presentation_entierement_passe():
    at = AppTest.from_file(MAIN, default_timeout=60)
    at.session_state["ecran"] = "presentation"
    at.run()
    assert at.title[0].value == "🧭 Quiz de présentation"
    at.text_input[0].set_value("Etoile42").run()  # le pseudo est obligatoire
    cliquer(at, "Suivant")
    nb = 0
    while at.session_state["ecran"] == "presentation":
        cliquer(at, "Passer")
        assert not at.exception
        nb += 1
    assert nb == 4  # pas de question « spécialités » sans situation
    assert at.session_state["ecran"] == "quiz"
    profil = at.session_state["profil"]
    assert profil["pseudo"] == "Etoile42" and profil["situation"] is None and profil["diplomes"] == []


def test_pseudo_obligatoire():
    at = AppTest.from_file(MAIN, default_timeout=60)
    at.session_state["ecran"] = "presentation"
    at.run()
    assert at.text_input[0].label == "Pseudonyme"
    for valeur in ["", "   "]:
        at.text_input[0].set_value(valeur).run()
        assert bouton(at, "Suivant").disabled
        assert not any(b.label == "Passer" for b in at.button)
        assert any("Choisis un pseudo pour continuer." in m.value for m in at.info)
    at.text_input[0].set_value("Etoile42").run()
    assert not bouton(at, "Suivant").disabled
    cliquer(at, "Suivant")
    assert not at.exception
    assert at.session_state["etape"] == "age"
    assert "Question 2 /" in at.get("progress")[0].proto.text


def test_quiz_de_presentation_rempli_avec_specialites():
    at = AppTest.from_file(MAIN, default_timeout=60)
    at.session_state["ecran"] = "presentation"
    at.run()
    # 1. pseudo refusé puis accepté
    at.text_input[0].set_value("Jean Dupont").run()
    assert at.error and bouton(at, "Suivant").disabled
    at.text_input[0].set_value("Etoile42").run()
    cliquer(at, "Suivant")
    # 2. âge
    at.selectbox[0].set_value("17 ans").run()
    cliquer(at, "Suivant")
    # 3. situation à 2 niveaux
    at.selectbox[0].set_value("Lycée général").run()
    at.selectbox[1].set_value("Terminale générale").run()
    cliquer(at, "Suivant")
    # 4. spécialités (seulement en 1re / Tle générale)
    assert "Tes spécialités" in at.multiselect[0].label
    at.multiselect[0].set_value(["Mathématiques", "Physique-chimie"]).run()
    cliquer(at, "Suivant")
    # 5. diplômes : liste fermée
    at.multiselect[0].set_value(["Brevet (DNB)"]).run()
    cliquer(at, "Suivant")
    # 6. objectif puis lancement
    at.radio[0].set_value("Première orientation").run()
    cliquer(at, "← Précédent")
    assert at.multiselect[0].value == ["Brevet (DNB)"]  # réponse gardée
    cliquer(at, "Suivant")
    cliquer(at, "Lancer le quiz")
    assert not at.exception
    assert at.session_state["ecran"] == "quiz"
    p = at.session_state["profil"]
    assert (p["pseudo"], p["age"], p["categorie"], p["situation"]) == (
        "Etoile42", "17 ans", "Lycée général", "Terminale générale")
    assert p["specialites"] == ["Mathématiques", "Physique-chimie"]
    assert p["diplomes"] == ["Brevet (DNB)"] and p["objectif"] == "Première orientation"


def test_images_banniere(tmp_path):
    from app.accueil import images_banniere
    assert images_banniere(tmp_path / "absent") == []
    for nom in ["b.png", "a.jpg", "notes.md", "c.webp", "d.jpeg", "e.png"]:
        (tmp_path / nom).write_bytes(b"")
    assert [p.name for p in images_banniere(tmp_path)] == ["a.jpg", "b.png", "c.webp", "d.jpeg"]


def test_ancien_ecran_demarrage_et_parcours_metier_formation():
    at = AppTest.from_file(MAIN, default_timeout=60)
    at.session_state["ecran"] = "demarrage"
    debloquer(at)
    at.run()
    assert at.session_state["ecran"] == "presentation"
    # Métiers du domaine : tous les métiers, sans questionnaire → ordre alphabétique
    at.session_state["ecran"] = "metiers"
    at.session_state["domaine_choisi"] = "commerce_gestion"
    at.run()
    assert not at.exception
    assert any("Ordre alphabétique" in c.value for c in at.caption)
    cliquer(at, "Voir la fiche")
    assert at.session_state["ecran"] == "fiche_metier" and not at.exception
    # Fiche d'un métier de metiers.csv : types de formation reliés aux formations Parcoursup (HYPOTHÈSE)
    at.session_state["metier_choisi"] = "expert_comptable"
    at.run()
    assert not at.exception
    assert [m.label for m in at.metric] == ["Salaire débutant", "Recrutements prévus en 2026",
                                           "Recrutements jugés difficiles"]
    textes = " ".join(m.value for m in at.markdown)
    assert "Types de formation" in textes and "Marché actuel" in textes
    assert "BTS - Services - Comptabilité et gestion" in textes
    assert any("HYPOTHÈSE (filière + mots-clés" in c.value for c in at.caption)
    assert bouton(at, "Voir la formation")
    # Écran Formation (liste des établissements Parcoursup) pour un intitulé réel
    at.session_state["formation_choisie"] = "BTS - Services - Comptabilité et gestion"
    at.session_state["ecran"] = "etablissements"
    at.run()
    assert not at.exception
    assert at.metric[0].label == "Type" and len(at.dataframe) == 1
    # un questionnaire ouvert depuis ici revient ici
    cliquer(at, "⚪ Ressources et contraintes")
    cliquer(at, "Terminer plus tard")
    assert at.session_state["ecran"] == "etablissements"
    assert not at.exception


def test_metiers_du_domaine_top10_pourquoi_voir_plus():
    at = AppTest.from_file(MAIN, default_timeout=60)
    debloquer(at)
    at.session_state["reponses"] = {str(i): "oui" for i in (2, 6, 11, 25, 39, 66, 67)}  # cartes santé
    at.session_state["ecran"] = "metiers"
    at.session_state["domaine_choisi"] = "sante"
    at.run()
    assert not at.exception
    assert len([b for b in at.button if b.label.startswith("Voir la fiche")]) == 10
    assert sum(c.value.startswith("💡 Pourquoi :") for c in at.caption) == 10
    cliquer(at, "Voir plus")
    assert len([b for b in at.button if b.label.startswith("Voir la fiche")]) > 10


def test_parcours_resultats_questionnaire_et_opportunites():
    at = AppTest.from_file(MAIN, default_timeout=60).run()
    assert not at.exception

    # Passer directement au quiz puis tout aimer
    at.session_state["ecran"] = "quiz"
    at.session_state["presentation_finie"] = True
    at.run()
    while at.session_state["ecran"] == "quiz":
        cliquer(at, "👍")
    assert not at.exception
    assert at.session_state["ecran"] == "resultat"

    textes =" ".join(m.value for m in at.markdown)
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
    debloquer(at)
    at.run()
    for titre in ["Intérêts et passions", "Environnement géographique", "Ressources et contraintes",
                  "Personnalité et façon d'apprendre", "Ambitions et objectifs"]:
        cliquer(at, f"⚪ {titre}")
        assert not at.exception
        assert at.title[0].value == titre
        cliquer(at, "Terminer plus tard")
