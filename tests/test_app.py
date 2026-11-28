"""Parcours de l'appli avec AppTest (sans navigateur).

Fusion pablo-app + feature/charles-donnees : tests de Charles (questions 1 à 5 obligatoires, précision
de la formation, « Ce que tu cherches » en 2 colonnes) et de Pablo (barre latérale sans questionnaires,
Mes opportunités, swipe), adaptés au quiz de départ unique (15 questions, app/quiz_depart.py).
Les tests de Charles sur l'ancienne barre latérale verrouillée (6 boutons) sont retirés : la barre
latérale n'a plus que « Mes pistes » et « Mes opportunités ».
Le parcours complet des 15 questions est dans tests/test_parcours_general.py.
"""

from pathlib import Path

from streamlit.testing.v1 import AppTest

MAIN = str(Path(__file__).resolve().parent.parent / "app" / "main.py")
MESSAGE_REPONSE = "Réponds à cette question pour continuer."
OBJECTIFS_ATTENDUS = ["Première orientation", "Me réorienter", "Reprendre des études", "Je ne sais pas encore"]
OBJECTIFS_SUPPRIMES = ["Me spécialiser", "Trouver une formation en alternance"]


def cliquer(at, debut):
    bouton(at, debut).click().run()
    assert not at.exception, at.exception


def bouton(at, debut):
    return next(b for b in list(at.button) + list(at.sidebar.button) if b.label.startswith(debut))


def debloquer(at):
    """Quiz de départ fini + 10 cartes répondues."""
    at.session_state["presentation_finie"] = True
    at.session_state["reponses"] = {str(i): "non" for i in range(1, 11)}


def quiz_apres_presentation():
    at = AppTest.from_file(MAIN, default_timeout=60)
    at.session_state["ecran"] = "quiz"
    at.session_state["presentation_finie"] = True
    return at.run()


def presentation_a_l_etape(etape, profil=None):
    at = AppTest.from_file(MAIN, default_timeout=60)
    at.session_state["ecran"] = "presentation"
    at.session_state["etape"] = etape
    if profil:
        at.session_state["profil"] = profil
    return at.run()


def textes(at):
    return " ".join(m.value for m in list(at.markdown) + list(at.caption) + list(at.warning))


def liste(at, label):
    return next(s for s in at.selectbox if s.label == label)


def bloque(at, message=MESSAGE_REPONSE):
    """« Continuer » grisé, pas de « Passer », message sous le bouton."""
    assert bouton(at, "Continuer").disabled
    assert not any(b.label == "Passer" for b in at.button)
    assert any(message in m.value for m in at.info)
    return True


def debloque(at):
    assert not bouton(at, "Continuer").disabled and not at.info
    return True


# --- Swipe et résultats --------------------------------------------------------------------------

def test_zero_carte_voir_mes_resultats():
    at = quiz_apres_presentation()
    assert "0 / 100" in at.get("progress")[0].proto.text
    cliquer(at, "📊 Voir mes résultats")
    assert at.session_state["ecran"] == "resultat"
    assert "Résultats peu fiables" in at.warning[0].value
    assert bouton(at, "← Continuer à swiper (0 / 100)")


def test_une_carte_puis_resultats_puis_retour_au_swipe():
    at = quiz_apres_presentation()
    cliquer(at, "👍")
    assert "1 / 100" in at.get("progress")[0].proto.text
    cliquer(at, "📊 Voir mes résultats")
    assert any("Résultats peu fiables" in w.value for w in at.warning)
    cliquer(at, "← Continuer à swiper")
    assert at.session_state["ecran"] == "quiz" and "1 / 100" in at.get("progress")[0].proto.text
    for _ in range(12):
        cliquer(at, "👍")
    cliquer(at, "📊 Voir mes résultats")
    assert not any("Résultats peu fiables" in w.value for w in at.warning)
    assert len(at.session_state["reponses"]) == 13


def test_100_cartes_tous_les_domaines_a_70_pourcent_ou_plus():
    at = quiz_apres_presentation()
    while at.session_state["ecran"] == "quiz":
        cliquer(at, "👍")
    assert at.session_state["ecran"] == "resultat" and len(at.session_state["reponses"]) == 100
    blocs = [m.value for m in at.markdown if 'class="pourcentage-domaine"' in m.value]
    pourcentages = [int(b.split('pourcentage-domaine">')[1].split(" %")[0]) for b in blocs]
    assert len(pourcentages) > 3 and all(p >= 70 for p in pourcentages)
    assert pourcentages == sorted(pourcentages, reverse=True)
    assert any("70 % de compatibilité ou plus" in s.value for s in at.success)
    assert not any(b.label.startswith("← Continuer à swiper") for b in at.button)


def test_compatibilite_moyenne_trois_meilleurs():
    at = AppTest.from_file(MAIN, default_timeout=60)
    at.session_state["ecran"] = "resultat"
    at.session_state["reponses"] = {**{str(i): "non" for i in range(1, 31)}, "1": "oui", "2": "oui"}
    at.run()
    assert not at.exception
    assert any("Compatibilité moyenne : réponds à plus de cartes" in w.value for w in at.warning)
    assert len([m for m in at.markdown if 'class="pourcentage-domaine"' in m.value]) == 3


def test_barre_laterale_sans_questionnaires_ni_verrou():
    at = quiz_apres_presentation()
    assert [b.label for b in at.sidebar.button] == ["🧭 Mes pistes", "✨ Mes opportunités"]
    assert all(not b.disabled for b in at.sidebar.button)
    assert not any("🔒" in c.value for c in at.sidebar.caption)


def test_je_ne_sais_pas_vaut_une_demi_carte_pour_la_fiabilite():
    at = quiz_apres_presentation()
    for _ in range(8):
        cliquer(at, "👍")
    for _ in range(3):
        cliquer(at, "⏭")
    assert "Résultats peu fiables" in textes(at)  # 8 + 3 × 0,5 = 9,5
    cliquer(at, "⏭")  # 8 + 4 × 0,5 = 10
    assert "Résultats peu fiables" not in textes(at)


def test_que_des_je_ne_sais_pas_aucune_piste():
    at = quiz_apres_presentation()
    for _ in range(20):
        cliquer(at, "⏭")
    cliquer(at, "📊 Voir mes résultats")
    assert any("aucun 👍" in w.value for w in at.warning)


def test_anciens_ecrans():
    at = AppTest.from_file(MAIN, default_timeout=60)
    at.session_state["ecran"] = "questionnaire"
    at.run()
    assert at.session_state["ecran"] == "resultat" and not at.exception
    for ancien in ["qcm", "demarrage"]:  # QCM général séparé supprimé → quiz de départ
        at = AppTest.from_file(MAIN, default_timeout=60)
        at.session_state["ecran"] = ancien
        at.run()
        assert at.session_state["ecran"] == "presentation" and not at.exception


def test_resultats_sans_bouton_vers_l_ancien_qcm():
    at = quiz_apres_presentation()
    for _ in range(12):
        cliquer(at, "👍")
    cliquer(at, "📊 Voir mes résultats")
    assert not any("questions sur toi" in b.label for b in at.button)
    assert "Pourquoi ce domaine te correspond" in textes(at)


def test_accueil_sans_image_puis_commencer():
    at = AppTest.from_file(MAIN, default_timeout=60).run()
    assert not at.exception and at.session_state["ecran"] == "accueil"
    assert len(at.sidebar.button) == 0  # pas de barre latérale sur l'accueil
    t = " ".join(m.value for m in at.markdown)
    assert "Trouve ta voie, même si tu ne sais pas encore quoi faire" in t
    assert t.count('class="carte-accueil') == 14
    cliquer(at, "Commencer")
    assert at.session_state["ecran"] == "presentation"
    assert len(at.sidebar.button) == 2 and bouton(at, "🧭 Mes pistes").disabled


# --- Questions 1 à 5 : obligatoires (règle de Charles) -------------------------------------------

def test_etape_pseudo_et_age_obligatoires():
    at = presentation_a_l_etape("pseudo")
    assert at.text_input[0].label == "Pseudonyme"
    assert bloque(at, "Choisis un pseudo pour continuer.")
    at.text_input[0].set_value("   ").run()
    assert bloque(at, "Choisis un pseudo pour continuer.")
    at.text_input[0].set_value("Jean Dupont").run()
    assert at.error and bloque(at, "Corrige ton pseudo pour continuer.")
    at.text_input[0].set_value("Etoile42").run()
    assert at.pills[0].value is None and bloque(at, "Choisis ton âge pour continuer.")
    at.pills[0].set_value("18 ans").run()
    assert debloque(at)
    cliquer(at, "Continuer")
    assert at.session_state["etape"] == "situation"
    assert at.session_state["profil"]["age"] == "18 ans"
    assert at.get("progress")[0].proto.text == "2 / 14"


def test_etape_situation_obligatoire_avec_precision_et_autre():
    at = presentation_a_l_etape("situation")
    assert bloque(at)
    cliquer(at, "Études supérieures")
    assert at.pills[0].value is None and bloque(at)  # catégorie seule : pas assez
    at.pills[0].set_value("BTS").run()
    assert bloque(at)  # la précision est obligatoire dès qu'elle s'affiche
    liste(at, "Ta spécialité de BTS").set_value("Autre").run()
    assert bloque(at)  # « Autre » sans texte
    at.text_input[0].set_value("Métiers de l'eau").run()
    assert debloque(at)
    cliquer(at, "Continuer")
    assert at.session_state["etape"] == "diplomes"


def test_categorie_choisie_bien_visible_et_changement_remet_a_zero():
    at = presentation_a_l_etape("situation")
    cliquer(at, "Lycée général")
    assert [b.label for b in at.button if b.proto.type == "primary" and b.key.startswith("choix_")] == [
        "Lycée général"]
    at.pills[0].set_value("Terminale générale").run()
    cliquer(at, "Lycée technologique")
    assert at.session_state["profil"].get("situation") is None


def test_precision_formation_en_cours_bts_puis_ecole_ingenieurs_autre():
    at = presentation_a_l_etape("situation")
    cliquer(at, "Études supérieures")
    at.pills[0].set_value("BTS").run()
    bts = liste(at, "Ta spécialité de BTS")
    assert "Comptabilité et gestion" in bts.options and bts.options[-1] == "Autre"
    bts.set_value("Comptabilité et gestion").run()
    assert at.session_state["diplome_detail"]["en_cours"]["precision"] == "Comptabilité et gestion"
    assert any(c.value.startswith("RÉEL · Parcoursup") for c in at.caption)
    cliquer(at, "Continuer")
    cliquer(at, "← Précédent")
    assert liste(at, "Ta spécialité de BTS").value == "Comptabilité et gestion"  # réponse gardée
    at.pills[0].set_value("École d'ingénieurs").run()
    inge = liste(at, "Ta spécialité d'école d'ingénieurs")
    assert inge.value is None and "Informatique et numérique" in inge.options
    inge.set_value("Autre").run()
    at.text_input[0].set_value("Robotique").run()
    assert at.session_state["diplome_detail"]["en_cours"] == {
        "type": "École d'ingénieurs", "precision": "Autre", "autre": "Robotique"}


def test_situation_deja_precise_sans_2e_liste():
    at = presentation_a_l_etape("situation")
    cliquer(at, "Lycée technologique")
    at.pills[0].set_value("Terminale technologique — STMG").run()
    assert len(at.selectbox) == 0 and len(at.text_input) == 0
    assert at.session_state["diplome_detail"]["en_cours"] == {}
    assert debloque(at)


def test_en_emploi_le_secteur_apparait_et_est_obligatoire():
    at = presentation_a_l_etape("situation")
    cliquer(at, "En emploi")  # une seule situation dans cette catégorie
    secteur = liste(at, "Dans quel secteur travailles-tu ?")
    assert secteur.value is None and secteur.options[-1] == "Autre"
    assert {"Commerce / vente", "Santé / social", "Fonction publique"} <= set(secteur.options)
    assert bloque(at)
    secteur.set_value("BTP").run()
    assert debloque(at)
    cliquer(at, "Continuer")
    assert at.session_state["etape"] == "diplomes"
    assert at.session_state["diplome_detail"]["en_cours"]["precision"] == "BTP"
    assert at.session_state["profil"]["situation"] == "En emploi"


def test_etape_diplomes_obligatoire_avec_precisions():
    at = presentation_a_l_etape("diplomes")
    ecole = "Diplôme d'école (ingénieurs, commerce…)"
    assert bloque(at)
    at.pills[0].set_value([ecole]).run()
    assert bloque(at)  # type d'école pas choisi
    liste(at, "Ton école").set_value("École d'ingénieurs").run()
    assert bloque(at)
    liste(at, "Ta spécialité (école d'ingénieurs)").set_value("Mécanique").run()
    assert debloque(at)
    at.pills[0].set_value([ecole, "Bac général"]).run()
    assert bloque(at)  # spécialités du bac pas cochées
    next(m for m in at.multiselect if m.label.startswith("Tes spécialités de terminale")).set_value(["Arts"]).run()
    assert debloque(at)
    cliquer(at, "Continuer")
    assert at.session_state["etape"] == "objectif"  # pas de spécialités sans situation
    assert at.session_state["diplome_detail"]["obtenus"][ecole] == {
        "precision": "Mécanique", "autre": "", "ecole": "École d'ingénieurs"}


def test_etape_specialites_obligatoire_et_maximum():
    profil = {"categorie": "Lycée général", "situation": "Terminale générale"}
    at = presentation_a_l_etape("specialites", profil)
    assert at.get("progress")[0].proto.text == "4 / 15"
    assert bloque(at)
    at.pills[0].set_value(["Mathématiques", "Physique-chimie", "Arts"]).run()
    assert at.session_state["profil"]["specialites"] == ["Mathématiques", "Physique-chimie"]  # 2 au maximum
    assert debloque(at)
    cliquer(at, "Continuer")
    assert at.session_state["etape"] == "objectif"


def boutons_objectif(at):
    return [b for b in at.button if b.label in OBJECTIFS_ATTENDUS]


def test_objectif_en_deux_colonnes_choix_unique():
    at = presentation_a_l_etape("objectif")
    assert not at.radio
    colonnes = [c for c in at.columns if any(b.label in OBJECTIFS_ATTENDUS for b in c.button)]
    assert len(colonnes) == 2
    gauche, droite = ([b.label for b in c.button] for c in colonnes)
    assert gauche == OBJECTIFS_ATTENDUS[:2] and droite == OBJECTIFS_ATTENDUS[2:]
    assert not any(b.label in OBJECTIFS_SUPPRIMES for b in at.button)
    assert bloque(at)
    next(b for b in colonnes[1].button if b.label == "Reprendre des études").click().run()
    assert at.session_state["profil"]["objectif"] == "Reprendre des études"
    assert [b.label for b in boutons_objectif(at) if b.proto.type == "primary"] == ["Reprendre des études"]
    cliquer(at, "Je ne sais pas encore")
    assert [b.label for b in boutons_objectif(at) if b.proto.type == "primary"] == ["Je ne sais pas encore"]
    cliquer(at, "Continuer")
    assert at.session_state["etape"] == "interets_matieres_aimees"  # puis les questions facultatives


def test_ancien_objectif_supprime_n_est_plus_accepte():
    at = presentation_a_l_etape("objectif", {"objectif": "Me spécialiser"})
    assert bloque(at)
    assert not any(b.proto.type == "primary" for b in boutons_objectif(at))


# --- Questions 6 à 15 : facultatives -------------------------------------------------------------

def test_matieres_en_chips_avec_emoji_et_passer():
    at = presentation_a_l_etape("interets_matieres_aimees")
    chips = at.pills[0]
    assert len(chips.options) == 20
    assert any(b.label == "Passer" for b in at.button) and not bouton(at, "Continuer").disabled
    chips.set_value(["Maths", "Droit"]).run()
    assert at.session_state["interets_matieres_aimees"] == ["Maths", "Droit"]
    cliquer(at, "Passer")
    assert at.session_state.get("interets_matieres_aimees") is None
    assert at.session_state["etape"] == "matieres_difficiles"


def test_derniere_question_cout_et_bourse_puis_swipe():
    at = presentation_a_l_etape("famille_cout")
    assert at.get("progress")[0].proto.text == "14 / 14"
    cliquer(at, "À surveiller")
    assert at.session_state["famille_cout"] == "À surveiller"
    assert [b.label for b in at.button if b.proto.type == "primary" and b.key.startswith("choix_")] == [
        "À surveiller"]
    next(b for b in at.button if b.key == "choix_famille_boursier_0").click().run()
    assert at.session_state["famille_boursier"] == "Oui"
    cliquer(at, "Lancer le swipe")
    assert at.session_state["ecran"] == "quiz"


# --- Métiers, opportunités, recommencer ----------------------------------------------------------

def test_metiers_du_domaine_10_maximum_avec_pourcentage():
    at = AppTest.from_file(MAIN, default_timeout=60)
    debloquer(at)
    at.session_state["reponses"] = {str(i): "oui" for i in (2, 6, 11, 25, 39, 66, 67)}  # cartes santé
    at.session_state["ecran"] = "metiers"
    at.session_state["domaine_choisi"] = "sante"
    at.run()
    assert not at.exception
    assert len([b for b in at.button if b.label.startswith("Voir la fiche")]) == 10
    assert not any(b.label.startswith("Voir plus") for b in at.button)
    badges = [m.value for m in at.markdown if 'class="badge-pourcentage"' in m.value]
    pourcentages = [int(b.split("<span>")[1].split(" %")[0]) for b in badges]
    assert len(pourcentages) == 10 and all(0 <= p <= 100 for p in pourcentages)
    cliquer(at, "Voir la fiche")
    assert at.session_state["ecran"] == "fiche_metier"
    assert [s.value for s in at.subheader][:2] == ["Présentation", "Les détails"]


def test_fiche_metier_formations_et_lieu():
    at = AppTest.from_file(MAIN, default_timeout=60)
    debloquer(at)
    at.session_state["ecran"] = "fiche_metier"
    at.session_state["metier_choisi"] = "expert_comptable"
    at.run()
    assert not at.exception
    assert [m.label for m in at.metric] == ["Salaire débutant", "Recrutements prévus en 2026",
                                           "Recrutements jugés difficiles"]
    t = " ".join(m.value for m in at.markdown)
    assert "Marché actuel" in t and "BTS - Services - Comptabilité et gestion" in t
    assert not any(b.label.startswith("Voir les établissements") for b in at.button)
    assert any("Indique ta localisation pour voir les écoles près de chez toi" in m.value for m in at.info)
    # Mes opportunités ouvert depuis ici revient ici
    cliquer(at, "✨ Mes opportunités")
    cliquer(at, "← Revenir")
    assert at.session_state["ecran"] == "fiche_metier"


def test_resultats_puis_opportunites_avec_l_alternance():
    at = AppTest.from_file(MAIN, default_timeout=60)
    at.session_state["ecran"] = "resultat"
    at.session_state["presentation_finie"] = True
    at.run()
    cliquer(at, "✨ Mes opportunités")
    assert at.session_state["ecran"] == "opportunites"
    assert any("aucune piste particulière" in s.value for s in at.success)
    at.session_state["remuneration_rapide"] = "Oui : en alternance, payé·e pendant mes études"
    at.session_state["famille_boursier"] = "Je ne sais pas"
    at.run()
    t = " ".join(m.value for m in at.markdown)
    assert "Alternance et apprentissage" in t and "tu devras travailler pendant tes études" in t
    assert "tu ne sais pas si tu es boursier·e" in t
    assert "À VÉRIFIER" in t and "droit à" not in t
    cliquer(at, "← Revenir")
    assert at.session_state["ecran"] == "resultat"


def test_matiere_aimee_ajoute_une_raison_aux_resultats():
    at = AppTest.from_file(MAIN, default_timeout=60)
    at.session_state["ecran"] = "resultat"
    at.session_state["reponses"] = {}
    at.session_state["interets_matieres_aimees"] = ["SVT"]
    at.run()
    assert not at.exception
    t = " ".join(m.value for m in at.markdown)
    assert "Santé" in t and "tu aimes SVT" in t


def test_metiers_dans_la_continuite_du_but_informatique():
    at = AppTest.from_file(MAIN, default_timeout=60)
    debloquer(at)
    at.session_state["diplome_detail"] = {"en_cours": {"type": "BUT", "precision": "Informatique"}, "obtenus": {}}
    at.session_state["ecran"] = "metiers"
    at.session_state["domaine_choisi"] = "donnees_chiffres"
    at.run()
    assert any("Dans la continuité de ta formation actuelle (BUT Informatique)" in c.value for c in at.caption)
    at.session_state["profil"] = {"objectif": "Me réorienter"}
    at.run()
    assert not any("continuité" in c.value for c in at.caption)


def test_recommencer_efface_tout():
    at = presentation_a_l_etape("situation")
    cliquer(at, "Études supérieures")
    at.pills[0].set_value("BUT").run()
    liste(at, "Ta spécialité de BUT").set_value("Informatique").run()
    at.session_state["interets_matieres_aimees"] = ["Maths"]
    at.session_state["geo_code_postal"] = "35000"
    at.session_state["ecran"] = "resultat"
    at.run()
    cliquer(at, "↺ Recommencer")
    for cle in ["diplome_detail", "interets_matieres_aimees", "geo_code_postal"]:
        assert cle not in at.session_state
    assert at.session_state["ecran"] == "accueil"


def test_images_banniere(tmp_path):
    from app.accueil import images_banniere
    assert images_banniere(tmp_path / "absent") == []
    for nom in ["b.png", "a.jpg", "notes.md", "c.webp", "d.jpeg", "e.png"]:
        (tmp_path / nom).write_bytes(b"")
    assert [p.name for p in images_banniere(tmp_path)] == ["a.jpg", "b.png", "c.webp", "d.jpeg"]
