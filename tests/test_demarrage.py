from engine.demarrage import (
    AUTRE, BTS_BUT, CHAMPS_PAGES, CPGE, ECOLE, ETABLISSEMENT_PAGE, LYCEE_GENERAL, LYCEE_PRO,
    LYCEE_TECHNO, MODES_APPRENTISSAGE, NB_ETAPES, OBJECTIFS, SERIE_PAGE, SITUATION_AUTRE,
    SITUATIONS, SPECIALITES, SPECIALITES_PAGE, SUP, TITRES_ETAPES, TRANCHES_NIVEAU,
    TYPES_ETABLISSEMENT, UNIVERSITE, VOIE_PRO_PAGE, categorie, contenu_page_3,
    demande_specialites, demande_specialites_terminale, etape_precedente, etape_suivante,
    nettoyer_profil, serie_techno, type_etablissement_probable, valider_specialites,
)


def test_situations_ont_une_categorie_valide():
    assert set(SITUATIONS.values()) <= {LYCEE_GENERAL, LYCEE_TECHNO, LYCEE_PRO, SUP, AUTRE}
    assert SITUATION_AUTRE in SITUATIONS


def test_exemples_de_la_demande_presents():
    for libelle in ["Terminale générale", "Terminale technologique — STMG", "Terminale professionnelle",
                    "L1 — Droit", "L1 — PASS", "L1 — LAS", "L2 — Économie-gestion", "BTS", "BUT",
                    "École d'ingénieurs", "École de commerce", "Master"]:
        assert libelle in SITUATIONS, libelle


def test_categories():
    assert categorie("Terminale technologique — STMG") == LYCEE_TECHNO
    assert categorie("Terminale professionnelle") == LYCEE_PRO
    assert categorie("L1 — Droit") == SUP
    assert categorie("inconnu") == AUTRE


def test_specialites_officielles():
    assert len(SPECIALITES) == 13
    assert len(set(SPECIALITES)) == 13
    assert len(OBJECTIFS) == 4


def test_qui_voit_les_specialites():
    assert demande_specialites("Terminale générale")
    assert demande_specialites("Première générale")
    assert not demande_specialites("Terminale technologique — STMG")
    assert demande_specialites_terminale("Terminale générale")
    assert not demande_specialites_terminale("Première générale")


def test_valider_specialites():
    a, b, c, d = SPECIALITES[:4]
    assert valider_specialites([a, b, c], [a, b]) == []
    assert valider_specialites([a, b, c]) == []
    assert valider_specialites([]) == []
    assert valider_specialites([a, b, c, d])            # plus de 3 en 1re
    assert valider_specialites([a, b, c], [a])          # 1 seule en terminale
    assert valider_specialites([a, b, c], [a, d])       # d pas en 1re


def test_six_etapes():
    assert NB_ETAPES == 6
    assert set(TITRES_ETAPES) == set(CHAMPS_PAGES) == set(range(1, 7))


def test_contenu_page_3_selon_la_formation():
    assert contenu_page_3("Terminale générale") == SPECIALITES_PAGE
    assert contenu_page_3("Première générale") == SPECIALITES_PAGE
    assert contenu_page_3("Terminale technologique — STMG") == SERIE_PAGE
    assert contenu_page_3("Terminale professionnelle") == VOIE_PRO_PAGE
    assert contenu_page_3("CAP") == VOIE_PRO_PAGE
    assert contenu_page_3("L1 — Droit") == ETABLISSEMENT_PAGE
    assert contenu_page_3("BTS") == ETABLISSEMENT_PAGE
    assert contenu_page_3("Seconde générale et technologique") is None
    assert contenu_page_3(SITUATION_AUTRE) is None
    assert contenu_page_3(None) is None


def test_serie_techno():
    assert serie_techno("Terminale technologique — STMG") == "STMG"
    assert serie_techno("Première technologique — STI2D") == "STI2D"
    assert serie_techno("L1 — Droit") is None
    assert serie_techno(None) is None


def test_type_etablissement_probable():
    assert type_etablissement_probable("L2 — Économie-gestion") == UNIVERSITE
    assert type_etablissement_probable("BUT") == BTS_BUT
    assert type_etablissement_probable("CPGE scientifique") == CPGE
    assert type_etablissement_probable("École d'ingénieurs") == ECOLE
    assert type_etablissement_probable("Master") is None
    for libelle in SITUATIONS:
        assert type_etablissement_probable(libelle) in TYPES_ETABLISSEMENT + [None]


def test_navigation_saute_la_page_3_si_rien_a_demander():
    assert etape_suivante(2, "Terminale générale") == 3
    assert etape_suivante(2, SITUATION_AUTRE) == 4
    assert etape_precedente(4, "Terminale générale") == 3
    assert etape_precedente(4, SITUATION_AUTRE) == 2
    assert etape_precedente(1, None) == 1
    assert etape_suivante(NB_ETAPES, None) == NB_ETAPES


def test_niveau_en_tranches_sans_note_exacte():
    assert TRANCHES_NIVEAU == ["Moins de 10", "10-12", "12-14", "14-16", "Plus de 16"]
    assert len(MODES_APPRENTISSAGE) == 3


def test_nettoyer_profil_vide_les_champs_sans_rapport():
    brut = {
        "situation": "L1 — Droit", "pseudo": "  Étoile ", "serie": "STMG",
        "specialites_premiere": ["Mathématiques"], "type_etablissement": UNIVERSITE,
        "nom_etablissement": "  ", "texte_aime": " foot ", "objectifs": None,
    }
    p = nettoyer_profil(brut)
    assert p["pseudo"] == "Étoile"
    assert p["categorie"] == SUP
    assert p["serie"] is None and p["specialites_premiere"] == []
    assert p["type_etablissement"] == UNIVERSITE and p["nom_etablissement"] is None
    assert p["texte_aime"] == "foot" and p["texte_refuse"] == ""
    assert p["objectifs"] == [] and p["situation_autre"] is None


def test_nettoyer_profil_premiere_sans_specialites_terminale():
    p = nettoyer_profil({"situation": "Première générale", "specialites_premiere": SPECIALITES[:3],
                         "specialites_terminale": SPECIALITES[:2]})
    assert p["specialites_premiere"] == SPECIALITES[:3]
    assert p["specialites_terminale"] == []
