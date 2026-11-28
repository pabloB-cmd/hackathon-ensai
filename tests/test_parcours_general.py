"""Nouveau parcours : présentation → QCM général → swipe → 3 domaines → 10 métiers → 10 formations
→ établissements (seulement si le bloc Lieu est rempli). Effets mesurés sur les vraies données."""

from functools import lru_cache
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from app.qcm import QUESTIONS_EN_CARTES

from engine.metiers import (
    charger_donnees, charger_formations_metier, etablissements, formations_du_metier, metiers_du_domaine,
)
from engine.profil import charger_domaines
from engine.questionnaires import general, lieu, reponses_depuis
from engine.questionnaires.commun import MULTI
from engine.questionnaires.lieu import filtrer_etablissements, formations_equivalentes
from engine.questionnaires.personnalite import ENCADRE, PRATIQUE
from engine.score_metiers import classer, infos_formations, rangs_salaires

MAIN = str(Path(__file__).resolve().parent.parent / "app" / "main.py")
DEP = "Ille-et-Vilaine"
FORMATION_TEST = "BTS - Services - Comptabilité et gestion"
FORMATIONS_LIEU = [FORMATION_TEST, "CPGE - ECG"]  # la 2e a des internats (Parcoursup 2025)
METIERS_TEST = ["expert_comptable", "infirmier_ide", "data_scientist", "avocat_affaires", "developpeur_fullstack", "assistant_comptable_gestion_administratif"]
# Réponses volontairement neutres : aucun effet attendu.
NEUTRES = {"Autre", "Un mélange des deux", "Ça dépend", "Les deux", general.NE_SAIS_PAS, general.COURT_ETUDES}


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
    gardes, _ = filtrer_etablissements(etablissements(libelle, r), r)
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
    ("ambition_court_terme", [general.COURT_ALTERNANCE], "metiers"),
    ("ambition_long_terme", [general.LONG_SALAIRE], "metiers"),
    ("remuneration_rapide", general.REMU_ALTERNANCE, "formations"),
    ("geo_departement", DEP, "etablissements"),
    ("geo_rester_parents", lieu.NON, "etablissements"),
    ("geo_autre_region", lieu.NON, "etablissements"),
    ("geo_temps_trajet_max", "Moins de 30 min", "etablissements"),
]


def test_chaque_question_est_testee():
    testees = {c for c, _, _ in CAS} | {"geo_equivalent_ailleurs"}
    assert testees == {q["cle"] for q in general.QUESTIONS + lieu.QUESTIONS}


@pytest.mark.parametrize("cle, valeur, cible", CAS, ids=[c for c, _, _ in CAS])
def test_chaque_question_change_un_ordre(cle, valeur, cible):
    if cible == "metiers":
        assert change_metiers({cle: valeur})
    elif cible == "formations":
        assert change_formations({cle: valeur})
    else:
        base = {} if cle == "geo_departement" else {"geo_departement": DEP}
        assert any(liste_etablissements({**base, cle: valeur}, f) != liste_etablissements(base, f)
                   for f in FORMATIONS_LIEU)


@pytest.mark.parametrize("q", general.QUESTIONS, ids=lambda q: q["cle"])
def test_chaque_reponse_non_neutre_du_qcm_a_un_effet(q):
    sans_effet = []
    for option in q["options"]:
        if option in NEUTRES:
            continue
        reponse = {q["cle"]: [option] if q["type"] == "multi" else option}
        if not (change_metiers(reponse) or change_formations(reponse)):
            sans_effet.append(option)
    assert not sans_effet, sans_effet


def _libelle_absent_du_departement():
    formations = charger_formations_metier()["formations"]
    deps = formations.groupby("LIB_FOR_VOE_INS")["dep_lib"].apply(set)
    for libelle, d in deps.items():
        if DEP not in d and formations_equivalentes(
                libelle, {"geo_departement": DEP, "geo_equivalent_ailleurs": lieu.OUI}):
            return libelle
    return None


def test_formations_equivalentes_seulement_avec_oui():
    libelle = _libelle_absent_du_departement()
    assert libelle
    oui = formations_equivalentes(libelle, {"geo_departement": DEP, "geo_equivalent_ailleurs": lieu.OUI})
    assert 0 < len(oui) <= lieu.NB_EQUIVALENTES
    assert len({e["formation"] for e in oui}) == len(oui) and libelle not in {e["formation"] for e in oui}
    assert formations_equivalentes(libelle, {"geo_departement": DEP, "geo_equivalent_ailleurs": lieu.NON}) == []
    assert formations_equivalentes(libelle, {"geo_equivalent_ailleurs": lieu.OUI}) == []  # sans département
    assert formations_equivalentes(FORMATION_TEST, {"geo_departement": DEP,
                                                    "geo_equivalent_ailleurs": lieu.OUI}) == []  # existe ici


def test_rien_n_est_masque_sans_etablissement_proche():
    lignes = [{"rang_proximite": 2}, {"rang_proximite": 2}]
    assert filtrer_etablissements(lignes, {"geo_departement": DEP, "geo_temps_trajet_max": "Moins de 30 min"}) \
        == (lignes, 0)


# --- Formations : une ligne par intitulé, 10 au plus à l'écran -------------------------------

@pytest.mark.parametrize("id_metier", METIERS_TEST)
def test_formations_sans_doublon_avec_nombre_d_etablissements(id_metier):
    formations = formations_du_metier(id_metier, {})
    noms = [f["formation"] for f in formations]
    assert len(noms) == len(set(noms))
    assert all(f["nb_etablissements_metier"] >= 1 for f in formations)


# --- Parcours dans l'appli ------------------------------------------------------------------

def cliquer(at, debut):
    next(b for b in list(at.button) + list(at.sidebar.button) if b.label.startswith(debut)).click().run()


def boutons(at, debut):
    return [b for b in at.button if b.label.startswith(debut)]


def jusqu_au_qcm():
    at = AppTest.from_file(MAIN, default_timeout=60).run()
    cliquer(at, "Commencer")
    at.text_input[0].set_value("Etoile42").run()
    cliquer(at, "Suivant")
    # étapes obligatoires (branche de Charles) : une réponse par étape, plus de « Passer »
    at.selectbox[0].set_value("17 ans").run()  # âge : liste déroulante
    cliquer(at, "Suivant")
    at.selectbox[0].set_value("Sans activité / en recherche").run()
    at.selectbox[1].set_value("Sans activité").run()
    cliquer(at, "Suivant")
    at.multiselect[0].set_value(["Brevet (DNB)"]).run()
    cliquer(at, "Suivant")
    choisir(at, "Je ne sais pas encore")
    cliquer(at, "Suivant")  # un seul questionnaire : pas d'écran intermédiaire ni de « Continuer »
    assert at.session_state["ecran"] == "qcm" and not at.exception
    return at


def choisir(at, texte):
    """Clic sur la carte de réponse dont le texte est exactement « texte »."""
    next(b for b in at.button if b.label == texte).click().run()


def repondre(at, q, choix=None):
    """Répond à la question affichée (QCM obligatoire, branche de Charles) : 1re option par défaut."""
    if q["cle"] in QUESTIONS_EN_CARTES and q["type"] == MULTI:  # cartes à choix multiple : un clic par réponse
        for option in choix or [q["options"][0]]:
            choisir(at, option)
    elif q["cle"] in QUESTIONS_EN_CARTES:  # grandes cartes (app/choix_cartes.py)
        choisir(at, choix or q["options"][0])
    else:
        at.radio[0].set_value(choix or q["options"][0]).run()


def repondre_a_tout_le_qcm(at):
    for i, q in enumerate(general.QUESTIONS):
        repondre(at, q)
        cliquer(at, "Suivant")  # un seul bouton « Suivant », même après la dernière question


def du_swipe_a_la_fiche(at, avec_lieu):
    for _ in range(12):
        cliquer(at, "👍")
    cliquer(at, "Voir mes résultats")
    assert at.session_state["ecran"] == "resultat"
    cliquer(at, "Voir les métiers")
    assert at.session_state["ecran"] == "metiers"
    assert 0 < len([b for b in at.button if b.label == "+"]) <= 10  # cartes métier : « + » ouvre la fiche
    at.session_state["domaine_choisi"] = "commerce_gestion"  # domaine avec des formations Parcoursup
    at.session_state["metier_choisi"] = "expert_comptable"
    at.session_state["ecran"] = "fiche_metier"
    if avec_lieu:  # bloc « Trouver les écoles près de chez moi » entièrement rempli
        at.session_state["geo_departement"] = DEP
        for cle, valeur in [("geo_rester_parents", "Oui"), ("geo_autre_region", "Oui"), ("geo_ville", "Rennes"), ("geo_domicile", "Rester chez mes parents"), ("geo_bu", "Peu importe"), 
                            ("geo_temps_trajet_max", "Plus d'1 h"), ("geo_equivalent_ailleurs", "Non")]:
            at.session_state[cle] = valeur
    at.run()
    assert not at.exception
    cartes = [m for m in at.markdown if 'class="titre-carte"' in m.value]
    assert 0 < len(cartes) <= 10
    return at


def test_parcours_complet_sans_qcm_et_sans_lieu():
    at = jusqu_au_qcm()
    repondre_a_tout_le_qcm(at)  # plus de « Passer tout » : toutes les questions sont obligatoires
    assert at.session_state["ecran"] == "quiz"
    at = du_swipe_a_la_fiche(at, avec_lieu=False)
    assert not boutons(at, "Voir les établissements")
    assert boutons(at, "Voir la formation")  # le message de localisation est sur la page formation
    # Écran établissements ouvert quand même : message, pas de tableau
    at.session_state["formation_choisie"] = FORMATION_TEST
    at.session_state["ecran"] = "etablissements"
    at.run()
    assert not at.exception and len(at.dataframe) == 0
    assert any("Remplis « Trouver une école près de chez moi »" in i.value for i in at.info)


def test_parcours_complet_avec_qcm_et_lieu():
    at = jusqu_au_qcm()
    # questions à choix multiples (cartes) : réponse posée dans sa clé, comme des clics
    at.session_state["interets_matieres_aimees"] = ["Maths", "SES"]
    at.session_state["qualite_vie"] = [general.EQUILIBRE]
    at.session_state["ambition_long_terme"] = [general.LONG_SALAIRE]
    at.run()
    n = len(general.QUESTIONS)
    deja = 5  # questions de présentation avant le QCM (numérotation continue, sans spécialités)
    for i in range(n):
        assert f"Question {deja + i + 1} / {deja + n}" in at.get("progress")[0].proto.text
        q = general.QUESTIONS[i]
        if at.radio:
            at.radio[0].set_value(at.radio[0].options[0]).run()
        if q["type"] != MULTI:  # grandes cartes : même 1re option qu'avec le radio
            repondre(at, q)
        if q["cle"] == "matieres_difficiles":  # plus de « Passer » : une réponse obligatoire
            repondre(at, q, ["Philo"])
        elif q["type"] == MULTI and not at.session_state[q["cle"]]:
            repondre(at, q, [general.NE_SAIS_PAS])  # ambition_court_terme : réponse neutre
        cliquer(at, "Suivant")
        assert not at.exception
    assert at.session_state["ecran"] == "quiz" and at.session_state["qcm_fini"]
    assert at.session_state["interets_matieres_aimees"] == ["Maths", "SES"]
    assert at.session_state["perso_pratique_theorie"] == PRATIQUE
    assert at.session_state.get("matieres_difficiles") == ["Philo"]  # avant : None (« Passer » effaçait)
    assert reponses_depuis(at.session_state)["ambition_duree"] == "2 ans"  # remuneration_rapide
    at = du_swipe_a_la_fiche(at, avec_lieu=True)
    assert 0 < len(boutons(at, "Voir la formation")) <= 10
    boutons(at, "Voir la formation")[0].click().run()
    assert at.session_state["ecran"] == "etablissements" and not at.exception
    assert len(at.dataframe) >= 1


def test_qcm_precedent_revient_a_la_presentation():
    at = jusqu_au_qcm()
    repondre(at, general.QUESTIONS[0])  # question obligatoire
    cliquer(at, "Suivant")
    assert at.session_state["qcm_index"] == 1
    cliquer(at, "← Précédent")
    cliquer(at, "← Précédent")
    assert at.session_state["ecran"] == "presentation"
