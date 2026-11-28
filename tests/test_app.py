"""Parcours complet de l'appli avec AppTest (sans navigateur)."""

from pathlib import Path

from streamlit.testing.v1 import AppTest

from engine.demarrage import AGES, SPECIALITES

MAIN = str(Path(__file__).resolve().parent.parent / "app" / "main.py")


def cliquer(at, debut):
    bouton = next(b for b in list(at.button) + list(at.sidebar.button) if b.label.startswith(debut))
    bouton.click().run()


def choisir(at, texte):
    """Clic sur la carte de réponse dont le texte est exactement « texte » (app/choix_cartes.py)."""
    next(b for b in at.button if b.label == texte).click().run()


def cartes(at, options):
    return [b for b in at.button if b.label in options]


def bouton(at, debut):
    return next(b for b in list(at.button) + list(at.sidebar.button) if b.label.startswith(debut))


def debloquer(at):
    """Présentation finie + 10 cartes répondues."""
    at.session_state["presentation_finie"] = True
    at.session_state["reponses"] = {str(i): "non" for i in range(1, 11)}


def quiz_apres_presentation():
    at = AppTest.from_file(MAIN, default_timeout=60)
    at.session_state["ecran"] = "quiz"
    at.session_state["presentation_finie"] = True
    return at.run()


def textes(at):
    return " ".join(m.value for m in list(at.markdown) + list(at.caption) + list(at.warning))


def test_zero_carte_voir_mes_resultats():
    at = quiz_apres_presentation()
    assert not at.exception
    assert "0 / 100" in at.get("progress")[0].proto.text
    cliquer(at, "Voir mes résultats")
    assert not at.exception
    assert at.session_state["ecran"] == "resultat"
    # avant 10 cartes : écran bloqué (plus de résultats « peu fiables »)
    assert any("Encore 10 cartes pour voir tes domaines" in i.value for i in at.info)
    assert 'class="domaine-court"' not in " ".join(m.value for m in at.markdown)
    assert bouton(at, "← Continuer à swiper (0 / 100)")


def test_une_carte_puis_resultats_puis_retour_au_swipe():
    at = quiz_apres_presentation()
    cliquer(at, "👍")
    assert "1 / 100" in at.get("progress")[0].proto.text
    assert "Résultats peu fiables" in textes(at)
    cliquer(at, "Voir mes résultats")
    assert not at.exception
    assert any("Encore 9 cartes pour voir tes domaines" in i.value for i in at.info)  # écran bloqué
    avant = " ".join(m.value for m in at.markdown)
    # retour au swipe : on reprend à la 2e carte, puis les résultats sont recalculés
    cliquer(at, "← Continuer à swiper")
    assert at.session_state["ecran"] == "quiz"
    assert "1 / 100" in at.get("progress")[0].proto.text
    for _ in range(12):
        cliquer(at, "👍")
    cliquer(at, "Voir mes résultats")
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
    assert t.count('class="domaine-court"') >= 3 and "100 %" in t  # 3 domaines au moins, le 1er à 100 %
    assert not any("Résultats peu fiables" in w.value for w in at.warning)
    assert not any(b.label.startswith("← Continuer à swiper") for b in at.button)


def test_barre_laterale_sans_questionnaires_ni_verrou():
    at = quiz_apres_presentation()
    assert [b.label for b in at.sidebar.button] == ["Mes pistes", "Mes aides financières",
                                                    "Trouver une école près de chez moi"]
    assert all(not b.disabled for b in at.sidebar.button[:2])  # plus de verrouillage à 10 cartes
    # « Trouver une école » : grisé tant que le quiz n'est pas fini avec au moins 10 cartes swipées
    assert at.sidebar.button[2].disabled
    assert any("Termine le quiz et swipe au moins 10 cartes" in c.value for c in at.sidebar.caption)
    assert not any("🔒" in c.value for c in at.sidebar.caption)


def test_je_ne_sais_pas_vaut_une_demi_carte_pour_la_fiabilite():
    at = quiz_apres_presentation()
    for _ in range(8):
        cliquer(at, "👍")
    for _ in range(3):
        cliquer(at, "Je ne sais pas")
    assert "Résultats peu fiables" in textes(at)  # 8 + 3 × 0,5 = 9,5
    cliquer(at, "Je ne sais pas")  # 8 + 4 × 0,5 = 10
    assert "Résultats peu fiables" not in textes(at)


def test_que_des_je_ne_sais_pas_aucune_piste():
    at = quiz_apres_presentation()
    for _ in range(20):
        cliquer(at, "Je ne sais pas")
    cliquer(at, "Voir mes résultats")
    assert not at.exception
    assert any("aucun 👍" in w.value for w in at.warning)


def test_ancien_ecran_questionnaire_renvoie_aux_pistes():
    at = AppTest.from_file(MAIN, default_timeout=60)
    at.session_state["ecran"] = "questionnaire"
    at.run()
    assert at.session_state["ecran"] == "resultat" and not at.exception


def test_accueil_sans_image_puis_commencer():
    at = AppTest.from_file(MAIN, default_timeout=60).run()
    assert not at.exception
    assert at.session_state["ecran"] == "accueil"
    assert len(at.sidebar.button) == 0  # pas de barre latérale sur l'accueil
    textes = " ".join(m.value for m in at.markdown)
    assert "Swipe, trouve ton cap." in textes and "même si tu ne sais pas encore quoi faire" in textes
    assert "Trouve ta voie, même si tu ne sais pas encore quoi faire" in textes  # bandeau
    assert len(at.get("imgs")) <= 1  # au plus le logo : aucune image dans app/assets → pas de bannière
    assert textes.count('class="carte-accueil') == 14  # Bento Grid : tous les domaines de domaines.csv
    assert "Comment ça marche" in textes and "14 252 formations" in textes  # RÉEL : formations.csv
    assert "HYPOTHÈSE" in textes  # « 5 min » est une estimation de l'équipe
    cliquer(at, "Commencer")
    assert at.session_state["ecran"] == "presentation"
    assert len(at.sidebar.button) == 3  # barre latérale visible dès la présentation
    assert bouton(at, "Mes pistes").disabled
    assert not at.exception


def test_quiz_de_presentation_sans_passer_parcours_minimal():
    """Toutes les étapes sont obligatoires : jamais de « Passer », une réponse par étape."""
    at = AppTest.from_file(MAIN, default_timeout=60)
    at.session_state["ecran"] = "presentation"
    at.run()
    assert at.title[0].value == "Quiz de présentation"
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
    cliquer(at, "Suivant")  # un seul bouton « Suivant » : plus de « Continuer → »
    assert not at.exception
    assert at.session_state["ecran"] == "qcm"  # puis le QCM général, avant le swipe
    # même questionnaire : même titre, numérotation continue (5 questions de présentation + 9 du QCM)
    assert at.title[0].value == "Quiz de présentation"
    assert "Question 6 / 14" in at.get("progress")[0].proto.text
    assert not any("Quelques questions sur toi" in t.value for t in at.title)
    profil = at.session_state["profil"]
    assert (profil["pseudo"], profil["age"], profil["situation"], profil["diplomes"], profil["objectif"]) == (
        "Etoile42", "17 ans", "Sans activité", ["Brevet (DNB)"], "Je ne sais pas encore")


def test_age_obligatoire():
    at = AppTest.from_file(MAIN, default_timeout=60)
    at.session_state["ecran"] = "presentation"
    at.session_state["etape"] = "age"
    at.run()
    assert any('class="titre-question">Ton âge<' in m.value for m in at.markdown)
    age = at.selectbox[0]  # liste déroulante : un seul champ, toutes les options au clic
    assert age.label == "Ton âge" and age.options == AGES and age.value is None  # rien par défaut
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
    assert any("Tes spécialités (2 au maximum)" in m.value for m in at.markdown)
    choisir(at, "Mathématiques")
    choisir(at, "Physique-chimie")
    cliquer(at, "Suivant")
    # 5. diplômes : liste fermée
    at.multiselect[0].set_value(["Brevet (DNB)"]).run()
    cliquer(at, "Suivant")
    # 6. objectif puis lancement
    cliquer(at, "Première orientation")
    cliquer(at, "← Précédent")
    assert at.multiselect[0].value == ["Brevet (DNB)"]  # réponse gardée
    cliquer(at, "Suivant")
    cliquer(at, "Suivant")
    assert not at.exception
    assert at.session_state["ecran"] == "qcm"
    assert "Question 7 / 15" in at.get("progress")[0].proto.text  # 6 questions de présentation + 9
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
    cliquer(at, "+")
    assert at.session_state["ecran"] == "fiche_metier" and not at.exception
    # Fiche d'un métier de metiers.csv : types de formation reliés aux formations Parcoursup (HYPOTHÈSE)
    at.session_state["metier_choisi"] = "expert_comptable"
    at.run()
    assert not at.exception
    # fiche réorganisée : présentation, pourquoi, salaire, formations ; plus de recrutements ni de marché
    assert [m.label for m in at.metric] == ["Début de carrière"]
    assert [h.value for h in at.subheader] == ["Présentation du métier", "Pourquoi ça pourrait te plaire",
                                               "Salaire", "Les formations pour y arriver"]
    textes = " ".join(m.value for m in at.markdown)
    assert "Types de formation" not in textes and "Marché actuel" not in textes
    assert "→" not in textes  # « Pourquoi » rédigé en phrases
    assert "BTS - Services - Comptabilité et gestion" in textes
    notes = [c.value for c in at.caption if "Sources" in c.value]
    assert len(notes) == 1 and "HYPOTHÈSE (filière + mots-clés" in notes[0]  # une seule note en bas
    # Fiche métier : plus de bloc Lieu, bouton vers la page de chaque formation
    assert not any(b.label.startswith("Voir les établissements") for b in at.button)
    assert bouton(at, "Voir la formation")
    # Écran Formation pour un intitulé réel : sans lieu, pas d'établissements, message de localisation
    at.session_state["formation_choisie"] = "BTS - Services - Comptabilité et gestion"
    at.session_state["ecran"] = "etablissements"
    at.run()
    assert not at.exception and len(at.dataframe) == 0
    assert any("Remplis « Trouver une école près de chez moi » pour voir les établissements" in m.value for m in at.info)
    assert bouton(at, "Trouver une école près de chez moi")  # bouton vers le questionnaire de localisation
    assert any(e.value == "La formation en bref" for e in at.subheader)  # rubriques par type de formation
    # Questionnaire de localisation rempli (réponses enregistrées) → 10 établissements au plus, les plus proches
    for cle, valeur in [("geo_departement", "Ille-et-Vilaine"), ("geo_rester_parents", "Oui"), ("geo_ville", "Rennes"), ("geo_domicile", "Rester chez mes parents"), ("geo_bu", "Peu importe"), 
                        ("geo_autre_region", "Oui"), ("geo_temps_trajet_max", "Plus d'1 h"),
                        ("geo_equivalent_ailleurs", "Non")]:
        at.session_state[cle] = valeur
    at.run()
    assert not at.exception
    assert at.metric[0].label == "Type" and len(at.dataframe) == 1
    # Mes aides financières ouvert depuis ici revient ici
    cliquer(at, "Mes aides financières")
    cliquer(at, "← Revenir")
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
    assert len([b for b in at.button if b.label == "+"]) == 10  # 10 grandes cartes, « + » pour la fiche
    assert sum(c.value.startswith("💡 Pourquoi :") for c in at.caption) == 0  # plus de ligne « Pourquoi »
    t = " ".join(m.value for m in at.markdown)
    assert t.count('class="compat-metier"') == 10 and "Compatibilité 100 %" in t  # % sur chaque métier
    cliquer(at, "Voir les autres métiers (+")
    assert len([b for b in at.button if b.label == "+"]) > 10


def test_resultats_puis_opportunites_avec_l_alternance():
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

    textes = " ".join(m.value for m in at.markdown)
    assert textes.count('class="domaine-court"') >= 3 and "100 %" in textes
    assert "Pourquoi ce domaine te correspond" not in textes  # détail fermé par défaut
    cliquer(at, "En savoir plus")
    textes = " ".join(m.value for m in at.markdown)
    assert "Pourquoi ce domaine te correspond" in textes
    assert "HYPOTHÈSE" in textes
    assert bouton(at, "Répondre aux questions sur toi")  # QCM sauté : on peut y revenir

    # Sans réponse : aucune piste
    # « Mes opportunités » (écran de Pablo) n'est plus dans le menu : ouvert directement
    at.session_state["ecran"] = "opportunites"
    at.run()
    assert at.session_state["ecran"] == "opportunites"
    assert any("aucune piste particulière" in s.value for s in at.success)
    # « Gagner ta vie rapidement : en alternance » → piste alternance (famille_travailler déduite)
    at.session_state["remuneration_rapide"] = "Oui : en alternance, payé·e pendant mes études"
    at.run()
    textes = " ".join(m.value for m in at.markdown)
    assert "Alternance et apprentissage" in textes
    assert "tu devras travailler pendant tes études" in textes
    assert "À VÉRIFIER" in textes and "droit à" not in textes
    cliquer(at, "← Revenir")
    assert at.session_state["ecran"] == "resultat"
    assert not at.exception


def test_matiere_aimee_ajoute_une_raison_aux_resultats():
    at = AppTest.from_file(MAIN, default_timeout=60)
    at.session_state["ecran"] = "resultat"
    at.session_state["reponses"] = {str(i): "non" for i in range(1, 11)}  # 10 cartes : résultats visibles
    at.session_state["interets_matieres_aimees"] = ["SVT"]
    at.run()
    assert not at.exception
    at.button(key="plus_sante").click().run()  # « En savoir plus » sur Santé
    textes = " ".join(m.value for m in at.markdown)
    assert "Santé" in textes and "tu aimes SVT" in textes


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
    # plus de phrase sous la question : la source reste dans engine/precisions.py (spec["source"])
    assert not any(c.value.startswith("RÉEL · Parcoursup") for c in at.caption)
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
    assert len(at.selectbox) == 2 and len(at.text_input) == 0  # catégorie + « Précise » (listes déroulantes)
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
    cliquer(at, "Suivant")
    assert not at.exception and at.session_state["ecran"] == "qcm"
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
    cliquer(at, "Recommencer")
    assert "diplome_detail" not in at.session_state


def test_metiers_dans_la_continuite_du_but_informatique():
    at = AppTest.from_file(MAIN, default_timeout=60)
    debloquer(at)
    at.session_state["diplome_detail"] = {"en_cours": {"type": "BUT", "precision": "Informatique"}, "obtenus": {}}
    at.session_state["ecran"] = "metiers"
    at.session_state["domaine_choisi"] = "donnees_chiffres"
    at.run()
    assert not at.exception
    # La ligne « Pourquoi » n'est plus affichée (cartes métier courtes) : la continuité se voit dans l'ordre.
    def ordre():
        return [m.value for m in at.markdown if 'class="titre-carte"' in m.value]
    avec = ordre()
    # « Me réorienter » : plus de bonus de continuité pour la formation en cours → l'ordre change
    at.session_state["profil"] = {"objectif": "Me réorienter"}
    at.run()
    assert not at.exception and ordre() != avec


def test_en_emploi_secteur_puis_autre():
    at = presentation_a_l_etape("situation")
    at.selectbox[0].set_value("En emploi").run()  # une seule situation dans cette catégorie
    secteur = liste(at, "Dans quel secteur travailles-tu ?")
    assert secteur.value is None
    assert {"Commerce / vente", "Santé / social", "Fonction publique"} <= set(secteur.options)
    assert secteur.options[-1] == "Autre"
    assert not any("à vérifier par Axel" in c.value for c in at.caption)  # plus de phrase sous la question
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
    """« Suivant » (ou « Continuer ») grisé, pas de « Passer », message sous le bouton."""
    suivant = next(b for b in at.button if b.label.startswith(("Suivant", "Continuer")))
    assert suivant.disabled
    assert not any(b.label == "Passer" for b in at.button)
    assert any(message in m.value for m in at.info)
    return True


def debloque(at):
    suivant = next(b for b in at.button if b.label.startswith(("Suivant", "Continuer")))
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
    assert at.selectbox[0].value is None and bloque(at)  # liste déroulante vide au départ
    assert at.selectbox[0].placeholder == "Choisis ta situation"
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
    assert any("Tes spécialités (2 au maximum)" in m.value for m in at.markdown) and bloque(at)
    assert [b.label for b in cartes(at, SPECIALITES)] == SPECIALITES
    choisir(at, "Mathématiques")
    assert debloque(at)
    # 2 au maximum : les autres cartes se grisent ; un 2e clic décoche
    choisir(at, "Arts")
    assert at.session_state["profil"]["specialites"] == ["Arts", "Mathématiques"]  # ordre de la liste
    assert all(b.disabled for b in cartes(at, SPECIALITES) if b.label not in ("Arts", "Mathématiques"))
    choisir(at, "Arts")
    assert at.session_state["profil"]["specialites"] == ["Mathématiques"]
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
    cliquer(at, "Suivant")
    assert at.session_state["ecran"] == "qcm"  # QCM général de Pablo, avant le swipe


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
    cliquer(at, "Suivant")
    assert at.session_state["ecran"] == "qcm"  # QCM général de Pablo, avant le swipe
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
    cliquer(at, "Je ne sais pas")
    assert at.session_state["reponses"] == {premiere: "oui", deuxieme: "non", troisieme: "passe"}
    assert [premiere, deuxieme, troisieme] == ordre[:3]  # même ordre qu'avant
    assert list(at.session_state["ordre_cartes"]) == ordre
    assert "3 / 100" in at.get("progress")[0].proto.text
    assert not at.exception


def test_quiz_boutons_sous_la_carte_et_carte_de_secours():
    at = quiz_apres_presentation()
    labels = [b.label for b in at.button]
    assert labels.index("👎 Pas pour moi") < labels.index("👍 Ça m'intéresse") < labels.index("Je ne sais pas")
    # Carte texte de secours toujours présente dans la page (masquée par la CSS si le swipe est chargé).
    assert any('class="texte-carte-quiz"' in m.value for m in at.markdown)
    assert bouton(at, "Voir mes résultats")
