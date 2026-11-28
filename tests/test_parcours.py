"""Écrans Métiers du domaine → Fiche métier → Formation (engine/metiers.py ajouts + engine/parcours.py)."""

import pandas as pd

from engine.colonnes import A_COMPLETER
from engine.metiers import (
    NOTE_DUREE, condition_formation, etablissements, fiche_metier, formations_du_metier,
    metiers_du_domaine, metiers_proches, preparer_donnees, preparer_formations,
)
from engine.parcours import (
    ce_que_tu_fais, chiffres_metier, duree_filiere, marche_metier, nom_type_formation, phrase, resumer_salaire,
    taux_acces,
)

HYP = "HYPOTHÈSE"


def _lien(cle, reponse, type_lien, cible, condition, poids, explication):
    return {"cle_question": cle, "reponse": reponse, "type_lien": type_lien, "cible": cible,
            "condition": condition, "poids": str(poids), "explication_affichee": explication, "statut": HYP}


def _metier(id_, nom, domaine, centres, duree="3 ans", formations="", **autres):
    """Colonnes de metiers.csv + colonnes facultatives (centres, durée, codes Parcoursup) pour tester la méthode."""
    m = {"id": id_, "nom": nom, "domainId": domaine, "secondaryDomainIds": "", "formationIds": "licence_arts",
         "salaire": "", "description": f"Le métier de {nom} consiste à faire des choses.",
         "marcheActuel": "", "previsionFinEtudes": "",
         "ambition_duree": duree, "centres_interet": centres, "formations_parcoursup": formations}
    m.update(autres)
    return m


METIERS = preparer_donnees(
    pd.DataFrame([
        _lien("interets_loisirs", "Dessin", "centre_interet", "j'aime dessiner",
              "contenu dans centres_interet", 1, "Dessin → j'aime dessiner"),
    ]),
    pd.DataFrame([
        _metier("A1", "animateur 3D", "arts", "j'aime écrire"),
        _metier("A2", "illustrateur", "arts", "j'aime dessiner", formations="F1;F2;F3;F4"),
        _metier("A3", "bédéiste", "arts", "j'aime écrire", duree="5 ans"),
        _metier("S1", "infirmier", "sante", "je souhaite prendre soin des autres"),
        _metier("S2", "art-thérapeute", "sante", "", secondaryDomainIds="arts"),
    ]),
)


def _regle(cle, reponse, colonne, condition, effet, poids, explication):
    return {"cle_question": cle, "reponse": reponse, "colonne": colonne, "condition": condition,
            "effet": effet, "poids": str(poids), "explication_affichee": explication, "statut": HYP}


def _formation(cod, libelle, etab, dep, region, fili="BTS", apprentissage="non", statut="Publics", taux="50"):
    return {"cod_aff_form": cod, "LIB_FOR_VOE_INS": libelle, "G_EA_LIB_VX": etab, "ville_etab": "Ville",
            "dep_lib": dep, "region_etab_aff": region, "Fili": fili, "Taux_acces_ens": taux, "capa_fin": "30",
            "lien_parcoursup": "", "statut_etablissement": statut, "apprentissage": apprentissage,
            "internat": "non", "cout_scolarite_onisep": ""}


FORMATIONS = preparer_formations(
    pd.DataFrame([
        _regle("(réponses des intérêts, qualités, motivations)", "(toutes)", "cod_aff_form",
               "la formation est dans formations_parcoursup d'un métier bien classé", "bonus", 2, "ignorée"),
        _regle("famille_travailler", "Oui", "apprentissage", "égal à oui", "bonus", 3,
               "En apprentissage : tu es payé·e pendant tes études"),
        _regle("geo_departement", "(département)", "dep_lib", "égal à la réponse", "tri", 0, "Près de chez toi"),
        _regle("geo_mobilite", "Ma région", "region_etab_aff", "égal à la région de geo_departement",
               "filtre souple", 0, "Dans ta région"),
        _regle("famille_cout", "Un vrai frein", "statut_etablissement", "différent de Publics", "vigilance", 0,
               "Établissement privé : vérifie le coût ({cout_scolarite_onisep})"),
        _regle("perso_social", "Timide", "capa_fin", "≤ 35 places", "bonus", 1, "Petite promotion"),
    ]),
    pd.DataFrame([
        _formation("F1", "BTS Design graphique", "Lycée A", "Gironde", "Nouvelle-Aquitaine"),
        _formation("F2", "Licence Arts plastiques", "Université B", "Rhône", "Auvergne-Rhône-Alpes",
                   fili="Licence", taux="80"),
        _formation("F3", "DN MADE Graphisme", "École C", "Nord", "Hauts-de-France", fili="Autre formation",
                   apprentissage="oui", statut="Privé", taux=""),
        _formation("F4", "BTS Design graphique", "Lycée D", "Rhône", "Auvergne-Rhône-Alpes", taux="20"),
        _formation("F5", "BTS Design graphique", "Lycée E", "Isère", "Auvergne-Rhône-Alpes", taux="60"),
    ]),
)


def noms(liste, cle="metier"):
    return [x[cle] for x in liste]


# --- Métiers du domaine -----------------------------------------------------------------------

def test_sans_qcm_tous_les_metiers_du_domaine_par_ordre_alphabetique():
    assert metiers_proches({}, donnees=METIERS) == []  # fonction de Charles inchangée
    res = metiers_du_domaine({}, "arts", METIERS)
    assert noms(res) == ["animateur 3D", "bédéiste", "illustrateur", "art-thérapeute"]  # secondaire en dernier
    assert [r["secondaire"] for r in res] == [False, False, False, True]
    assert all(r["raisons"] == [] and r["notes"] == [] for r in res)


def test_domaine_sans_metier():
    assert metiers_du_domaine({}, "droit_politique", METIERS) == []
    assert metiers_du_domaine({"interets_loisirs": ["Dessin"]}, "droit_politique", METIERS) == []


def test_un_profil_qcm_change_l_ordre_et_explique_pourquoi():
    res = metiers_du_domaine({"interets_loisirs": ["Dessin"]}, "arts", METIERS)
    assert noms(res) == ["illustrateur", "animateur 3D", "bédéiste", "art-thérapeute"]
    assert res[0]["raisons"] == ["Dessin → j'aime dessiner"]
    assert res[1]["raisons"] == []


def test_duree_trop_longue_en_fin_de_liste_mais_gardee():
    res = metiers_du_domaine({"ambition_duree": "3 ans"}, "arts", METIERS)
    assert noms(res) == ["animateur 3D", "illustrateur", "bédéiste", "art-thérapeute"]
    assert res[2]["notes"] == [NOTE_DUREE]


def test_fiche_metier():
    assert fiche_metier("inconnu", {}, METIERS) is None
    m = fiche_metier("A2", {"interets_loisirs": "Dessin"}, METIERS)
    assert m["metier"] == "illustrateur" and m["raisons"] == ["Dessin → j'aime dessiner"]
    assert m["types_formations"] == ["licence_arts"]
    assert m["salaire"] == ""  # case vide → affichée « Information à compléter »
    assert m["projets_recrutement_france_2026"] == ""  # colonne absente de metiers.csv → vide


# --- Formations d'un métier --------------------------------------------------------------------

def test_metier_sans_formation():
    assert formations_du_metier("A1", {}, METIERS, FORMATIONS) == []
    assert formations_du_metier("inconnu", {}, METIERS, FORMATIONS) == []


def test_formations_sans_qcm_regroupees_et_alphabetiques():
    res = formations_du_metier("A2", {}, METIERS, FORMATIONS)
    assert noms(res, "formation") == ["BTS Design graphique", "DN MADE Graphisme", "Licence Arts plastiques"]
    assert res[0]["nb_etablissements_metier"] == 2  # F1 et F4
    assert all(r["raisons"] == [] for r in res)


def test_travailler_pendant_les_etudes_met_l_apprentissage_d_abord():
    res = formations_du_metier("A2", {"famille_travailler": "Oui"}, METIERS, FORMATIONS)
    assert res[0]["formation"] == "DN MADE Graphisme"
    assert res[0]["raisons"] == ["En apprentissage : tu es payé·e pendant tes études (tu as répondu « Oui »)"]


def test_departement_met_le_plus_proche_d_abord():
    rep = {"geo_departement": "Rhône"}
    res = formations_du_metier("A2", rep, METIERS, FORMATIONS)
    assert res[0]["proximite"] == "ton département"
    assert "Près de chez toi (tu as répondu « Rhône »)" in res[0]["raisons"]
    assert res[-1]["proximite"] == "ailleurs"
    # Établissements du BTS : Rhône, puis même région (Isère), puis ailleurs (Gironde)
    etabs = etablissements("BTS Design graphique", rep, FORMATIONS)
    assert noms(etabs, "etablissement") == ["Lycée D", "Lycée E", "Lycée A"]
    assert noms(etabs, "proximite") == ["ton département", "ta région", "ailleurs"]


def test_vigilance_et_case_vide_dans_le_texte_de_la_regle():
    res = etablissements("DN MADE Graphisme", {"famille_cout": "Un vrai frein"}, FORMATIONS)
    assert res[0]["notes"] == [f"À vérifier : Établissement privé : vérifie le coût ({A_COMPLETER})"]
    assert res[0]["raisons"] == [] and res[0]["score"] == 0


def test_conditions_des_regles():
    assert condition_formation("≤ 35 places", "30", "", "")
    assert not condition_formation("≤ 35 places", "", "", "")
    assert condition_formation("≥ 30", "45.5", "", "")
    assert condition_formation("dans BTS;BUT", "BUT", "", "")
    assert not condition_formation("différent de Publics", "", "", "")
    assert condition_formation("égal à la région de geo_departement", "Occitanie", "aveyron", "Occitanie")


# --- Mise en forme : cases vides → Information à compléter ---------------------------------------

def test_cases_vides():
    assert [c["valeur"] for c in chiffres_metier({})] == [A_COMPLETER] * 3
    assert all(c["source"] for c in chiffres_metier({}))
    assert "RÉEL" not in " ".join(c["source"] for c in chiffres_metier({}))  # pas de source sans chiffre
    assert marche_metier({}) == [("Marché actuel", A_COMPLETER), ("À la fin de tes études", A_COMPLETER)]
    assert nom_type_formation("licence_droit") == "licence droit" and nom_type_formation("") == A_COMPLETER
    assert ce_que_tu_fais({}) == [A_COMPLETER]
    assert phrase("") == A_COMPLETER
    assert duree_filiere("Autre formation", {"Autre formation": ("", HYP)}) == (A_COMPLETER, HYP)
    assert duree_filiere("Inconnue", {}) == (A_COMPLETER, "")
    assert taux_acces([{"taux_acces": ""}]) == A_COMPLETER
    assert etablissements("Intitulé absent", {}, FORMATIONS) == []


def test_chiffres_et_puces_tires_des_donnees():
    m = {"salaire": "Entre 1900 et 3166 euros brut par mois",
         "projets_recrutement_france_2026": "1000.0", "projets_difficiles_france_2026": "250.0",
         "quotidien": "Sur le terrain : Il conçoit des images. Il travaille avec des clients. "
                      "Il respecte les délais. Il fait aussi autre chose."}
    assert [c["valeur"] for c in chiffres_metier(m)] == ["1 900 à 3 166 € brut/mois", "1 000 projets", "25 %"]
    assert ce_que_tu_fais(m) == ["Il conçoit des images.", "Il travaille avec des clients.",
                                 "Il respecte les délais."]
    assert resumer_salaire("A partir de 1868 euros brut par mois, hors primes") == "dès 1 868 € brut/mois"
    assert resumer_salaire("Variable selon les commandes") == "Variable selon les commandes"
    assert taux_acces([{"taux_acces": "7"}, {"taux_acces": "95"}, {"taux_acces": ""}]) == "de 7 % à 95 %"


def test_donnees_reelles_expert_comptable():
    """Données de data/ (metiers.csv) : types de formation, marché, salaire et établissements reliés."""
    m = fiche_metier("expert_comptable")
    assert m["domaine_principal"] == "commerce_gestion" and m["domaines_secondaires"] == ["droit_politique"]
    assert "dcg_expertise_comptable" in m["types_formations"]
    assert chiffres_metier(m)[0]["valeur"] != A_COMPLETER
    assert all(texte != A_COMPLETER for _, texte in marche_metier(m))
    formations = formations_du_metier("expert_comptable", {"geo_departement": "Isère"})
    assert "Diplôme de Comptabilité et de Gestion" in {f["formation"] for f in formations}
    assert any(f["proximite"] == "ton département" for f in formations)
    assert "expert_comptable" in noms(metiers_du_domaine({}, "droit_politique"), "id_metier")  # secondaire
