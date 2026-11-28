from engine.affiner import NE_PAS_REPONDRE, QUESTIONS, REGIONS, criteres_filtrage


def test_dix_huit_regions_uniques():
    assert len(REGIONS) == 18
    assert len(set(REGIONS)) == 18


def test_chaque_question_permet_de_ne_pas_repondre():
    assert set(QUESTIONS) == {"region", "mobilite", "besoin_argent", "soutien_famille"}
    for _, options in QUESTIONS.values():
        assert options[-1] == NE_PAS_REPONDRE


def test_ne_pas_repondre_donne_aucun_filtre():
    vide = {"region": None, "hors_region_ok": None, "privilegier_courtes_alternance": False,
            "etiquette": "HYPOTHÈSE"}
    assert criteres_filtrage({}) == vide
    assert criteres_filtrage({nom: NE_PAS_REPONDRE for nom in QUESTIONS}) == vide


def test_criteres_filtrage():
    c = criteres_filtrage({"region": "Bretagne", "mobilite": "Non", "besoin_argent": "Un peu"})
    assert c["region"] == "Bretagne"
    assert c["hors_region_ok"] is False
    assert c["privilegier_courtes_alternance"] is True
    assert criteres_filtrage({"soutien_famille": "Non"})["privilegier_courtes_alternance"] is True
    assert criteres_filtrage({"mobilite": "Ça dépend"})["hors_region_ok"] is None
