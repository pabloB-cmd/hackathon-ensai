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


def test_quiz_de_presentation_sans_passer_parcours_minimal():
    """Toutes les étapes sont obligatoires : jamais de « Passer », une réponse par étape."""
    at = AppTest.from_file(MAIN, default_timeout=60)
    at.session_state["ecran"] = "presentation"
    at.run()
    assert at.title[0].value == "🧭 Quiz de présentation"
    at.text_input[0].set_value("Etoile42").run()
    cliquer(at, "Suivant")
    at.selectbox[0].set_value("17 ans").run()
    cliquer(at, "Suivant")
    at.selectbox[0].set_value("Sans activité / en recherche").run()
    at.selectbox[1].set_value("Sans activité").run()
    cliquer(at, "Suivant")
    at.multiselect[0].set_value(["Brevet (DNB)"]).run()
    cliquer(at, "Suivant")
    cliquer(at, "Je ne sais pas encore")
    assert not any(b.label == "Passer" for b in at.button)
    cliquer(at, "Lancer le quiz")
    assert not at.exception and at.session_state["ecran"] == "quiz"
    profil = at.session_state["profil"]
    assert (profil["pseudo"], profil["age"], profil["situation"], profil["diplomes"], profil["objectif"]) == (
        "Etoile42", "17 ans", "Sans activité", ["Brevet (DNB)"], "Je ne sais pas encore")


def test_age_obligatoire():
    at = AppTest.from_file(MAIN, default_timeout=60)
    at.session_state["ecran"] = "presentation"
    at.session_state["etape"] = "age"
    at.run()
    age = at.selectbox[0]
    assert age.label == "Ton âge" and age.value is None  # la liste démarre vide
    assert age.placeholder == "Choisis ton âge"
    assert bouton(at, "Suivant").disabled
    assert not any(b.label == "Passer" for b in at.button)
    assert any("Choisis ton âge pour continuer." in m.value for m in at.info)
    age.set_value("16 ans").run()
    assert not bouton(at, "Suivant").disabled
    cliquer(at, "Suivant")
    assert not at.exception and at.session_state["etape"] == "situation"
    assert at.session_state["profil"]["age"] == "16 ans"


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
    cliquer(at, "Première orientation")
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


# --- Précision de la formation (2e liste) -------------------------------------------------------

def presentation_a_l_etape(etape):
    at = AppTest.from_file(MAIN, default_timeout=60)
    at.session_state["ecran"] = "presentation"
    at.session_state["etape"] = etape
    return at.run()


def liste(at, label):
    return next(s for s in at.selectbox if s.label == label)


def test_precision_formation_en_cours_bts_puis_ecole_ingenieurs_autre():
    at = presentation_a_l_etape("situation")
    at.selectbox[0].set_value("Études supérieures").run()
    at.selectbox[1].set_value("BTS").run()
    bts = liste(at, "Ta spécialité de BTS")
    assert "Comptabilité et gestion" in bts.options and bts.options[-1] == "Autre"
    bts.set_value("Comptabilité et gestion").run()
    assert at.session_state["diplome_detail"]["en_cours"]["precision"] == "Comptabilité et gestion"
    assert any(c.value.startswith("RÉEL · Parcoursup") for c in at.caption)
    # la réponse est gardée après un aller-retour
    cliquer(at, "Suivant")
    cliquer(at, "← Précédent")
    assert liste(at, "Ta spécialité de BTS").value == "Comptabilité et gestion"
    # autre situation : la précision repart de zéro ; « Autre » ouvre un champ libre
    at.selectbox[1].set_value("École d'ingénieurs").run()
    inge = liste(at, "Ta spécialité d'école d'ingénieurs")
    assert inge.value is None and "Informatique et numérique" in inge.options
    assert len(at.text_input) == 0
    inge.set_value("Autre").run()
    at.text_input[0].set_value("Robotique").run()
    assert at.session_state["diplome_detail"]["en_cours"] == {
        "type": "École d'ingénieurs", "precision": "Autre", "autre": "Robotique"}
    assert not at.exception


def test_situation_deja_precise_sans_2e_liste():
    at = presentation_a_l_etape("situation")
    at.selectbox[0].set_value("Lycée technologique").run()
    at.selectbox[1].set_value("Terminale technologique — STMG").run()
    assert len(at.selectbox) == 2 and len(at.text_input) == 0
    assert at.session_state["diplome_detail"]["en_cours"] == {}


def test_precisions_des_diplomes_obtenus_puis_lancement():
    at = presentation_a_l_etape("diplomes")
    ecole = "Diplôme d'école (ingénieurs, commerce…)"
    at.multiselect[0].set_value(["Bac général", "BTS", ecole]).run()
    bac = next(m for m in at.multiselect if m.label.startswith("Tes spécialités de terminale"))
    bac.set_value(["Mathématiques", "Sciences économiques et sociales (SES)"]).run()
    liste(at, "Ta spécialité de BTS").set_value("Comptabilité et gestion").run()
    liste(at, "Ton école").set_value("École de commerce").run()
    commerce = liste(at, "Ta spécialité (école de commerce)")
    assert "Finance" in commerce.options and commerce.options[-1] == "Autre"
    commerce.set_value("Finance").run()
    # BTS décoché : sa précision disparaît
    at.multiselect[0].set_value(["Bac général", ecole]).run()
    assert all(s.label != "Ta spécialité de BTS" for s in at.selectbox)
    cliquer(at, "Suivant")
    cliquer(at, "Reprendre des études")
    cliquer(at, "Lancer le quiz")
    assert not at.exception and at.session_state["ecran"] == "quiz"
    assert at.session_state["diplome_detail"]["obtenus"] == {
        "Bac général": {"precision": ["Mathématiques", "Sciences économiques et sociales (SES)"]},
        ecole: {"precision": "Finance", "autre": "", "ecole": "École de commerce"},
    }


def test_recommencer_efface_les_precisions():
    at = presentation_a_l_etape("situation")
    at.selectbox[0].set_value("Études supérieures").run()
    at.selectbox[1].set_value("BUT").run()
    liste(at, "Ta spécialité de BUT").set_value("Informatique").run()
    at.session_state["ecran"] = "resultat"
    at.run()
    cliquer(at, "↺ Recommencer")
    assert "diplome_detail" not in at.session_state


def test_metiers_dans_la_continuite_du_but_informatique():
    at = AppTest.from_file(MAIN, default_timeout=60)
    debloquer(at)
    at.session_state["diplome_detail"] = {"en_cours": {"type": "BUT", "precision": "Informatique"}, "obtenus": {}}
    at.session_state["ecran"] = "metiers"
    at.session_state["domaine_choisi"] = "donnees_chiffres"
    at.run()
    assert not at.exception
    assert any("Dans la continuité de ta formation actuelle (BUT Informatique)" in c.value for c in at.caption)
    # « Me réorienter » : plus de bonus de continuité pour la formation en cours
    at.session_state["profil"] = {"objectif": "Me réorienter"}
    at.run()
    assert not any("continuité" in c.value for c in at.caption)


def test_en_emploi_secteur_puis_autre():
    at = presentation_a_l_etape("situation")
    at.selectbox[0].set_value("En emploi").run()  # une seule situation dans cette catégorie
    secteur = liste(at, "Dans quel secteur travailles-tu ?")
    assert secteur.value is None
    assert {"Commerce / vente", "Santé / social", "Fonction publique"} <= set(secteur.options)
    assert secteur.options[-1] == "Autre"
    assert any("à vérifier par Axel" in c.value for c in at.caption)
    secteur.set_value("Informatique / numérique").run()
    assert at.session_state["diplome_detail"]["en_cours"] == {
        "type": "En emploi", "precision": "Informatique / numérique", "autre": ""}
    liste(at, "Dans quel secteur travailles-tu ?").set_value("Autre").run()
    at.text_input[0].set_value("Aéronautique").run()
    assert at.session_state["diplome_detail"]["en_cours"]["autre"] == "Aéronautique"
    assert at.session_state["profil"]["situation"] == "En emploi"
    assert not at.exception


# --- Toutes les étapes du quiz de présentation sont obligatoires ---------------------------------

MESSAGE_REPONSE = "Réponds à cette question pour continuer."


def bloque(at, message=MESSAGE_REPONSE):
    """« Suivant » (ou « Lancer le quiz ») grisé, pas de « Passer », message sous le bouton."""
    suivant = next(b for b in at.button if b.label.startswith(("Suivant", "Lancer le quiz")))
    assert suivant.disabled
    assert not any(b.label == "Passer" for b in at.button)
    assert any(message in m.value for m in at.info)
    return True


def debloque(at):
    suivant = next(b for b in at.button if b.label.startswith(("Suivant", "Lancer le quiz")))
    assert not suivant.disabled and not at.info
    return True


def test_etape_pseudo_obligatoire():
    at = presentation_a_l_etape("pseudo")
    assert bloque(at, "Choisis un pseudo pour continuer.")
    at.text_input[0].set_value("   ").run()
    assert bloque(at, "Choisis un pseudo pour continuer.")
    at.text_input[0].set_value("Etoile42").run()
    assert debloque(at)
    cliquer(at, "Suivant")
    assert at.session_state["etape"] == "age"


def test_etape_age_obligatoire():
    at = presentation_a_l_etape("age")
    assert at.selectbox[0].value is None
    assert bloque(at, "Choisis ton âge pour continuer.")
    at.selectbox[0].set_value("18 ans").run()
    assert debloque(at)
    cliquer(at, "Suivant")
    assert at.session_state["etape"] == "situation"


def test_etape_situation_obligatoire_avec_precision_et_autre():
    at = presentation_a_l_etape("situation")
    assert at.selectbox[0].value is None and bloque(at)
    at.selectbox[0].set_value("Études supérieures").run()
    assert at.selectbox[1].value is None and bloque(at)  # catégorie seule : pas assez
    at.selectbox[1].set_value("BTS").run()
    assert bloque(at)  # la précision est obligatoire dès qu'elle s'affiche
    liste(at, "Ta spécialité de BTS").set_value("Autre").run()
    assert bloque(at)  # « Autre » sans texte
    at.text_input[0].set_value("   ").run()
    assert bloque(at)
    at.text_input[0].set_value("Métiers de l'eau").run()
    assert debloque(at)
    cliquer(at, "Suivant")
    assert at.session_state["etape"] == "diplomes"


def test_etape_specialites_obligatoire():
    at = AppTest.from_file(MAIN, default_timeout=60)
    at.session_state["ecran"] = "presentation"
    at.session_state["profil"] = {"categorie": "Lycée général", "situation": "Terminale générale"}
    at.session_state["etape"] = "specialites"
    at.run()
    assert at.multiselect[0].label.startswith("Tes spécialités") and bloque(at)
    at.multiselect[0].set_value(["Mathématiques"]).run()
    assert debloque(at)
    cliquer(at, "Suivant")
    assert at.session_state["etape"] == "diplomes"


def test_etape_diplomes_obligatoire_avec_precisions():
    at = presentation_a_l_etape("diplomes")
    assert bloque(at)
    at.multiselect[0].set_value(["Diplôme d'école (ingénieurs, commerce…)"]).run()
    assert bloque(at)  # type d'école pas choisi
    liste(at, "Ton école").set_value("École d'ingénieurs").run()
    assert bloque(at)  # spécialité pas choisie
    liste(at, "Ta spécialité (école d'ingénieurs)").set_value("Mécanique").run()
    assert debloque(at)
    at.multiselect[0].set_value(["Diplôme d'école (ingénieurs, commerce…)", "Bac général"]).run()
    assert bloque(at)  # spécialités du bac pas cochées
    next(m for m in at.multiselect if m.label.startswith("Tes spécialités de terminale")).set_value(["Arts"]).run()
    assert debloque(at)
    cliquer(at, "Suivant")
    assert at.session_state["etape"] == "objectif"


def test_etape_objectif_obligatoire():
    at = presentation_a_l_etape("objectif")
    assert at.session_state["profil"].get("objectif") is None and bloque(at)
    assert not any(b.proto.type == "primary" for b in boutons_objectif(at))  # rien de choisi au départ
    cliquer(at, "Me réorienter")
    assert debloque(at)
    cliquer(at, "Lancer le quiz")
    assert at.session_state["ecran"] == "quiz"


def test_en_emploi_le_secteur_apparait_et_est_obligatoire():
    at = presentation_a_l_etape("situation")
    at.selectbox[0].set_value("En emploi").run()
    secteur = liste(at, "Dans quel secteur travailles-tu ?")  # juste sous la situation
    assert [s.label for s in at.selectbox] == ["Ta situation actuelle", "Dans quel secteur travailles-tu ?"]
    assert secteur.options == ["Commerce / vente", "Industrie", "BTP", "Santé / social", "Informatique / numérique",
                               "Banque / finance / assurance", "Éducation / formation", "Hôtellerie / restauration",
                               "Transport / logistique", "Fonction publique", "Agriculture / environnement",
                               "Arts / culture / communication", "Autre"]
    assert bloque(at)
    secteur.set_value("BTP").run()
    assert debloque(at)
    cliquer(at, "Suivant")
    assert at.session_state["etape"] == "diplomes"
    assert at.session_state["diplome_detail"]["en_cours"]["precision"] == "BTP"


OBJECTIFS_ATTENDUS = ["Première orientation", "Me réorienter", "Reprendre des études", "Je ne sais pas encore"]
OBJECTIFS_SUPPRIMES = ["Me spécialiser", "Trouver une formation en alternance"]


def boutons_objectif(at):
    return [b for b in at.button if b.label in OBJECTIFS_ATTENDUS]


def test_objectif_en_deux_colonnes_clic_colonne_de_droite():
    at = presentation_a_l_etape("objectif")
    assert not at.radio  # plus de st.radio : un bouton par proposition
    colonnes = [c for c in at.columns if any(b.label in OBJECTIFS_ATTENDUS for b in c.button)]
    assert len(colonnes) == 2
    gauche, droite = ([b.label for b in c.button] for c in colonnes)
    assert gauche == OBJECTIFS_ATTENDUS[:2] and droite == OBJECTIFS_ATTENDUS[2:]  # 2 à gauche, 2 à droite
    assert not any(b.label in OBJECTIFS_SUPPRIMES for b in at.button)
    assert bloque(at)
    next(b for b in colonnes[1].button if b.label == "Reprendre des études").click().run()
    assert at.session_state["profil"]["objectif"] == "Reprendre des études"  # même clé, même valeur
    choisis = [b.label for b in boutons_objectif(at) if b.proto.type == "primary"]
    assert choisis == ["Reprendre des études"]  # état « sélectionné » visible
    assert debloque(at)
    cliquer(at, "Je ne sais pas encore")  # choix unique : remplace le précédent
    assert at.session_state["profil"]["objectif"] == "Je ne sais pas encore"
    assert [b.label for b in boutons_objectif(at) if b.proto.type == "primary"] == ["Je ne sais pas encore"]
    cliquer(at, "Lancer le quiz")
    assert at.session_state["ecran"] == "quiz"
    assert at.session_state["profil"]["objectif"] == "Je ne sais pas encore"


def test_ancien_objectif_supprime_n_est_plus_accepte():
    """Un profil gardé en session avec un objectif supprimé ne débloque plus « Suivant »."""
    at = presentation_a_l_etape("objectif")
    at.session_state["profil"]["objectif"] = "Me spécialiser"
    at.run()
    assert bloque(at)
    assert not any(b.proto.type == "primary" for b in boutons_objectif(at))


# --- Quiz de cartes : swipe + boutons (app/swipe.py) ----------------------------------------------

def carte_courante(at):
    ordre = at.session_state["ordre_cartes"]
    return next(i for i in ordre if i not in at.session_state["reponses"])


def test_quiz_trois_boutons_enregistrent_oui_non_passe():
    at = quiz_apres_presentation()
    assert not at.exception
    ordre = list(at.session_state["ordre_cartes"])
    premiere = carte_courante(at)
    cliquer(at, "👍 Ça m'intéresse")
    deuxieme = carte_courante(at)
    cliquer(at, "👎 Pas pour moi")
    troisieme = carte_courante(at)
    cliquer(at, "⏭ Je ne sais pas")
    assert at.session_state["reponses"] == {premiere: "oui", deuxieme: "non", troisieme: "passe"}
    assert [premiere, deuxieme, troisieme] == ordre[:3]  # même ordre qu'avant
    assert list(at.session_state["ordre_cartes"]) == ordre
    assert "3 / 100" in at.get("progress")[0].proto.text
    assert not at.exception


def test_quiz_boutons_sous_la_carte_et_carte_de_secours():
    at = quiz_apres_presentation()
    labels = [b.label for b in at.button]
    assert labels.index("👎 Pas pour moi") < labels.index("👍 Ça m'intéresse") < labels.index("⏭ Je ne sais pas")
    # Carte texte de secours toujours présente dans la page (masquée par la CSS si le swipe est chargé).
    assert any('class="texte-carte-quiz"' in m.value for m in at.markdown)
    assert bouton(at, "📊 Voir mes résultats")
