import pandas as pd

from engine.metiers import (
    DUREE_NON_RENSEIGNEE,
    centres_touches,
    charger_donnees,
    duree_max,
    metiers_proches,
    normaliser_choix,
    source_metiers,
)

SOURCE = "Onisep, Idéo-Fiches métiers, MAJ octobre 2026 (data.gouv.fr)"


def _metier(id_, nom, domaine, duree):
    return {"id_metier": id_, "metier": nom, "description": f"desc {nom}", "quotidien": f"quot {nom}",
            "lien_onisep": f"https://onisep/{id_}", "domaine_principal": domaine,
            "ambition_duree": duree, "source": SOURCE}


DONNEES = {
    "vers_centres": {(cle, normaliser_choix(rep)): centres for (cle, rep), centres in {
        ("interets_loisirs", "dessin"): ["C_DESSIN"],
        ("interets_matieres_aimees", "maths"): ["C_CHIFFRES"],
        ("interets_matieres_reussies", "maths"): ["C_CHIFFRES"],
        ("perso_qualites", "créatif"): ["C_DESSIN", "C_CREER"],
    }.items()},
    "centres_du_metier": {
        "M1": ["C_DESSIN", "C_CREER"],  # illustrateur
        "M2": ["C_CHIFFRES"],           # comptable
        "M3": ["C_DESSIN"],             # durée vide
        "M4": ["C_AUTRE"],              # aucun centre commun
    },
    "libelles": {"C_DESSIN": "j'aime dessiner", "C_CHIFFRES": "j'aime manier les chiffres",
                 "C_CREER": "j'ai envie de créer"},
    "metiers": pd.DataFrame([
        _metier("M1", "illustrateur", "arts_design_communication", "3 ans"),
        _metier("M2", "comptable", "commerce_gestion", "5 ans"),
        _metier("M3", "dessinateur", "arts_design_communication", ""),
        _metier("M4", "autre", "sante", "2 ans"),
    ]).set_index("id_metier", drop=False),
}


def test_sans_reponse_ne_plante_pas():
    assert metiers_proches({}, donnees=DONNEES) == []
    assert duree_max({}) is None


def test_valeur_seule_acceptee():
    assert centres_touches({"interets_loisirs": "dessin"}, DONNEES) == {"C_DESSIN": ["tu aimes : dessin"]}


def test_classement_et_raison():
    rep = {"interets_loisirs": ["dessin"], "perso_qualites": ["créatif"], "interets_matieres_aimees": ["maths"]}
    res = metiers_proches(rep, donnees=DONNEES)
    assert [r["metier"] for r in res] == ["illustrateur", "dessinateur", "comptable"]
    assert "tu aimes : dessin → j'aime dessiner" in res[0]["raisons"]
    assert "tu es : créatif → j'ai envie de créer" in res[0]["raisons"]
    assert res[0]["score"] == 3
    assert all(r["source"] == SOURCE for r in res)


def test_filtre_domaine_principal():
    rep = {"interets_loisirs": ["dessin"], "interets_matieres_aimees": ["maths"]}
    res = metiers_proches(rep, domaine="commerce_gestion", donnees=DONNEES)
    assert [r["metier"] for r in res] == ["comptable"]


def test_filtre_duree_garde_les_durees_vides():
    rep = {"interets_loisirs": ["dessin"], "interets_matieres_aimees": ["maths"], "ambition_duree": "3 ans"}
    res = {r["metier"]: r for r in metiers_proches(rep, donnees=DONNEES)}
    assert set(res) == {"illustrateur", "dessinateur"}
    assert res["dessinateur"]["duree"] == DUREE_NON_RENSEIGNEE


def test_je_ne_sais_pas_pas_de_filtre():
    rep = {"interets_matieres_aimees": ["maths"], "ambition_duree": "je ne sais pas"}
    assert duree_max(rep) is None
    assert [r["metier"] for r in metiers_proches(rep, donnees=DONNEES)] == ["comptable"]


def test_vraies_donnees():
    rep = {"interets_loisirs": ["dessin"], "perso_qualites": ["créatif"], "ambition_duree": ["2 ans"]}
    res = metiers_proches(rep)
    assert 0 < len(res) <= 10
    for r in res:
        assert r["lien_onisep"].startswith("https://www.onisep.fr/")
        assert r["duree"] in {"0", "0 (bac)", "0 (CAP)", "2 ans", DUREE_NON_RENSEIGNEE}
    assert "octobre 2026" in source_metiers()


# --- Vrais choix codés dans engine/questionnaires/ (copiés depuis origin/main, commit 613dbee).
# Si engine.questionnaires est présent (après fusion de main), on lit directement le code.
CHOIX_CODES = {
    "interets_matieres_aimees": ["Maths", "Français", "Histoire-géo", "SES", "SVT", "Physique-chimie",
                                 "Philo", "Langues", "Informatique / NSI", "Arts", "Musique", "EPS"],
    "interets_loisirs": ["Sport", "Musique", "Jeux vidéo", "Dessin", "Lecture", "Écriture",
                         "Informatique / programmation", "Cuisine", "Photo / vidéo", "Bricolage", "Mode",
                         "Nature / animaux"],
    "interets_activites": ["Club sportif", "Association", "Bénévolat", "Délégué de classe", "Job",
                           "Conservatoire", "Compétitions"],
    "ambition_moteur": ["Aider les autres", "Créer", "Entreprendre", "Voyager", "Comprendre le monde",
                        "Bien gagner ma vie", "Être utile à la société", "La stabilité"],
    "perso_qualites": ["Curieux·se", "Créatif·ve", "Persévérant·e", "Rigoureux·se", "À l'écoute",
                       "Leader", "Manuel·le", "Sportif·ve"],
}
CHOIX_CODES["interets_matieres_reussies"] = CHOIX_CODES["interets_matieres_aimees"]
SANS_CENTRE = {"Autre", "Aucune"}  # choix volontairement non reliés à un centre


def _choix_du_code():
    try:
        from engine.questionnaires import ambitions, interets, personnalite
    except ImportError:
        return CHOIX_CODES
    opts = {q["cle"]: q["options"] for m in (interets, personnalite, ambitions) for q in m.QUESTIONS}
    return {cle: [o for o in opts[cle] if o not in SANS_CENTRE] for cle in CHOIX_CODES}


def test_normalisation():
    assert normaliser_choix("Informatique / NSI") == normaliser_choix("informatique/NSI")
    assert normaliser_choix("Curieux·se") == normaliser_choix("curieux")
    assert normaliser_choix("Être très encadré·e (petites classes, suivi)") == \
        normaliser_choix("être très encadré (petites classes, suivi)")
    assert normaliser_choix("À l’aise") == "a l'aise"


def test_chaque_choix_code_touche_un_centre():
    vers_centres = charger_donnees()["vers_centres"]
    manquants = [(cle, c) for cle, choix in _choix_du_code().items() for c in choix
                 if (cle, normaliser_choix(c)) not in vers_centres]
    assert manquants == []


def test_vrais_choix_donnent_des_metiers():
    rep = {"interets_loisirs": ["Dessin"], "perso_qualites": ["Créatif·ve"],
           "interets_matieres_aimees": ["Informatique / NSI"]}
    assert len(metiers_proches(rep)) == 10


def test_duree_plus_et_je_ne_sais_pas():
    assert duree_max({"ambition_duree": "Plus"}) == 99
    assert duree_max({"ambition_duree": "Je ne sais pas"}) is None
    assert duree_max({"ambition_duree": "3 ans"}) == 3


def test_regles_actives_tolerantes():
    from engine.metiers import regles_actives
    rep = {"geo_logement": "Oui, avec une aide", "perso_qualites": ["Sportif·ve"], "famille_travailler": "Oui"}
    actives = regles_actives(rep)
    assert set(actives["colonne"]) >= {"internat", "travail_physique", "en_exterieur", "apprentissage"}
    assert regles_actives({}).empty
