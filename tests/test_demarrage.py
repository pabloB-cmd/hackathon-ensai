import pytest

from engine.demarrage import (
    AGES, AUCUN_DIPLOME, CHAMPS_ETAPES, DIPLOMES, ETAPES, ETAPES_OBLIGATOIRES, OBJECTIF, OBJECTIFS, PSEUDO,
    SITUATION, SPECIALITES, SPECIALITES_ETAPE, TITRES_ETAPES, categorie_de, charger_diplomes,
    charger_situations, demande_specialites, diplomes_coherents, etape_precedente, etape_suivante,
    etapes, message_etape, nb_specialites_max, nettoyer_profil, numero_etape, reponse_valide,
    situations_par_categorie, valider_pseudo,
)

SERIES = ["STMG", "STI2D", "STL", "ST2S", "STD2A", "STHR", "S2TMD", "STAV"]


@pytest.fixture(scope="module")
def situations():
    return charger_situations()


@pytest.fixture(scope="module")
def diplomes():
    return charger_diplomes()


def test_referentiels_bien_formes(situations, diplomes):
    for df in (situations, diplomes):
        assert list(df.columns) == ["categorie", "libelle", "etiquette", "source"]
        assert not df["libelle"].duplicated().any()
        assert set(df["etiquette"]) == {"RÉEL"}
        assert (df["source"] != "").all()


def test_categories_de_situations(situations):
    assert list(situations_par_categorie(situations)) == [
        "Collège", "Lycée général", "Lycée technologique", "Lycée professionnel",
        "Études supérieures", "Apprentissage", "En emploi", "Sans activité / en recherche",
    ]
    libelles = set(situations["libelle"])
    for niveau in ["Première", "Terminale"]:
        for serie in SERIES:
            assert f"{niveau} technologique — {serie}" in libelles
    for lib in ["Terminale générale", "CAP", "BTS", "BUT", "Licence — L1", "PASS (parcours d'accès spécifique santé)",
                "L.AS (licence accès santé)", "Master", "Licence professionnelle"]:
        assert lib in libelles, lib
    assert categorie_de("Licence — L1", situations) == "Études supérieures"
    assert categorie_de("inconnu", situations) is None


def test_diplomes(diplomes):
    libelles = set(diplomes["libelle"])
    for lib in [AUCUN_DIPLOME, "Brevet (DNB)", "CAP", "BEP", "Bac général", "Bac professionnel", "DAEU (diplôme "
                "d'accès aux études universitaires)", "BTS", "BUT", "DUT", "Licence", "Licence professionnelle",
                "Master"]:
        assert lib in libelles, lib
    for serie in SERIES:
        assert f"Bac technologique — {serie}" in libelles


def test_diplomes_coherents():
    assert diplomes_coherents([AUCUN_DIPLOME]) == [AUCUN_DIPLOME]
    assert diplomes_coherents([AUCUN_DIPLOME, "CAP"]) == ["CAP"]
    assert diplomes_coherents(None) == []


def test_ages_et_objectifs():
    assert AGES[0] == "Moins de 15 ans" and AGES[-1] == "Plus de 25 ans"
    assert AGES[1:-1] == [f"{a} ans" for a in range(15, 26)]
    assert OBJECTIFS == ["Première orientation", "Me réorienter", "Reprendre des études", "Je ne sais pas encore"]
    assert len(SPECIALITES) == len(set(SPECIALITES)) == 13


@pytest.mark.parametrize("pseudo, ok", [
    ("", True), (None, True), ("Etoile42", True), ("Éloïse7", True), ("a" * 20, True),
    ("a" * 21, False), ("Jean Dupont", False), ("x@y", False), ("<script>", False),
])
def test_valider_pseudo(pseudo, ok):
    assert (valider_pseudo(pseudo) is None) == ok


def test_specialites_seulement_en_premiere_ou_terminale_generale():
    assert demande_specialites("Première générale") and nb_specialites_max("Première générale") == 3
    assert demande_specialites("Terminale générale") and nb_specialites_max("Terminale générale") == 2
    for autre in [None, "Seconde générale et technologique", "Terminale technologique — STMG", "Licence — L1"]:
        assert not demande_specialites(autre)
        assert SPECIALITES_ETAPE not in etapes(autre)
    assert etapes("Terminale générale") == ETAPES


def test_quinze_questions_dans_l_ordre():
    assert ETAPES == [PSEUDO, SITUATION, DIPLOMES, SPECIALITES_ETAPE, OBJECTIF,
                      "interets_matieres_aimees", "matieres_difficiles", "perso_pratique_theorie",
                      "perso_encadrement", "perso_seul_groupe", "qualite_vie", "ambition_court_terme",
                      "ambition_long_terme", "remuneration_rapide", "famille_cout"]
    assert set(TITRES_ETAPES) == set(ETAPES)
    assert set(CHAMPS_ETAPES) == ETAPES_OBLIGATOIRES == {PSEUDO, SITUATION, DIPLOMES, SPECIALITES_ETAPE, OBJECTIF}


def test_navigation():
    assert etapes(None) == [e for e in ETAPES if e != SPECIALITES_ETAPE]
    assert etape_suivante(SITUATION, None) == DIPLOMES
    assert etape_suivante(DIPLOMES, None) == OBJECTIF
    assert etape_suivante(DIPLOMES, "Première générale") == SPECIALITES_ETAPE
    assert etape_precedente(OBJECTIF, "Première générale") == SPECIALITES_ETAPE
    assert etape_precedente(DIPLOMES, None) == SITUATION
    assert etape_precedente(PSEUDO, None) is None
    assert etape_suivante(OBJECTIF, None) == "interets_matieres_aimees"
    assert etape_suivante("famille_cout", None) is None
    assert numero_etape(DIPLOMES, "Terminale générale") == (3, 15)
    assert numero_etape("famille_cout", None) == (14, 14)
    assert numero_etape("famille_cout", "Terminale générale") == (15, 15)


@pytest.mark.parametrize("profil, etape, ok", [
    ({"pseudo": "Etoile42"}, PSEUDO, False),  # âge manquant
    ({"pseudo": "Etoile42", "age": "17 ans"}, PSEUDO, True),
    ({"pseudo": "Jean Dupont", "age": "17 ans"}, PSEUDO, False),
    ({"situation": "Terminale générale", "specialites": SPECIALITES[:2]}, SPECIALITES_ETAPE, True),
    ({"situation": "Terminale générale", "specialites": SPECIALITES[:3]}, SPECIALITES_ETAPE, False),
    ({"diplomes": []}, DIPLOMES, False),
    ({}, "matieres_difficiles", True),  # questions 6 à 15 : facultatives
])
def test_reponse_valide(profil, etape, ok):
    assert reponse_valide(etape, profil) == ok


def test_messages():
    assert message_etape(PSEUDO, {}) == "Choisis un pseudo pour continuer."
    assert message_etape(PSEUDO, {"pseudo": "Etoile42"}) == "Choisis ton âge pour continuer."
    assert message_etape(PSEUDO, {"pseudo": "x y"}) == "Corrige ton pseudo pour continuer."


def test_nettoyer_profil_ne_garde_que_les_listes_officielles(situations, diplomes):
    brut = {
        "pseudo": "  Etoile42 ", "age": "17 ans", "categorie": "Lycée général",
        "situation": "Terminale générale", "specialites": SPECIALITES[:3] + ["Inventée"],
        "diplomes": [AUCUN_DIPLOME, "Brevet (DNB)", "Diplôme inventé"], "objectif": "Me réorienter",
    }
    p = nettoyer_profil(brut, situations, diplomes)
    assert p["pseudo"] == "Etoile42" and p["age"] == "17 ans"
    assert p["categorie"] == "Lycée général" and p["situation"] == "Terminale générale"
    assert p["specialites"] == SPECIALITES[:2]  # 2 au maximum en terminale
    assert p["diplomes"] == ["Brevet (DNB)"]
    assert p["objectif"] == "Me réorienter"
    assert p["texte_aime"] == p["texte_attire"] == p["texte_refuse"] == ""


def test_nettoyer_profil_valeurs_invalides_ou_vides(situations, diplomes):
    p = nettoyer_profil({"pseudo": "Jean Dupont", "age": "99 ans", "situation": "Licence — L1",
                         "specialites": SPECIALITES[:3], "objectif": "n'importe quoi"}, situations, diplomes)
    assert p["pseudo"] is None and p["age"] is None and p["objectif"] is None
    assert p["categorie"] == "Études supérieures" and p["specialites"] == []
    vide = nettoyer_profil({}, situations, diplomes)
    assert vide["situation"] is None and vide["categorie"] is None and vide["diplomes"] == []
