from engine.formations_proches import base_metier, condition_formation, formations_proches

ARTS = {"interets_loisirs": ["Dessin"], "perso_qualites": ["Créatif·ve"], "interets_matieres_aimees": ["Arts"]}


def cods(res):
    return {r["cod_aff_form"] for r in res}


def test_sans_reponse_ne_plante_pas():
    assert formations_proches({}) == []


def test_metiers_bien_classes_donnent_10_formations_avec_raisons():
    res = formations_proches(ARTS)
    assert len(res) == 10
    assert all(r["raisons"] and r["lien_parcoursup"].startswith("https://") for r in res)
    assert any(x.startswith("Mène à un métier qui te correspond : ") and "{metier}" not in x
               for x in res[0]["raisons"])
    assert "Parcoursup 2025" in res[0]["source"]


def test_base_metier():
    assert base_metier("illustrateur/trice") == "illustrateur"
    assert base_metier("chef/fe comptable") == "chef comptable"


def test_metier_cite():
    res = formations_proches({"ambition_metiers": "infirmière"})
    assert res and "Mène au métier que tu as cité" in res[0]["raisons"]


def test_zone_choisie_d_abord_sans_exclure():
    base = cods(formations_proches(ARTS, n=100_000))
    rep = {**ARTS, "geo_departement": "Finistère", "geo_mobilite": "Ma région"}
    res = formations_proches(rep, n=100_000)
    assert cods(res) == base
    zone = [r["dans_ta_zone"] for r in res]
    assert zone[0] is True and zone == sorted(zone, reverse=True)  # zone d'abord, puis le reste
    assert all(r["proximite"] in ("ton département", "ta région") for r in res if r["dans_ta_zone"])


def test_famille_n_exclut_jamais():
    base = cods(formations_proches(ARTS, n=100_000))
    rep = {**ARTS, "famille_cout": "Un vrai frein", "famille_travailler": "Oui", "famille_boursier": "Oui",
           "famille_equipement": "Difficilement"}
    res = formations_proches(rep, n=100_000)
    assert cods(res) == base
    prives = [r for r in res if r["statut"] not in ("Publics", "information non disponible")]
    assert prives and all(any(n.startswith("À vérifier : Établissement privé") and "{" not in n
                              for n in r["notes"]) for r in prives)


def test_ambition_duree_filtre_vraiment():
    res = formations_proches({**ARTS, "ambition_duree": "2 ans"}, n=100_000)
    assert res and {r["type"] for r in res} <= {"BTS", "CPGE", "Autre formation"}
    assert len(res) < len(formations_proches(ARTS, n=100_000))


def test_filtre_domaine():
    res = formations_proches(ARTS, domaine="arts_design_communication")
    assert res and all("arts_design_communication" in r["domaines"].split(";") for r in res)


def test_conditions_formation():
    assert condition_formation("dans BTS;BUT", "BUT", "", "")
    assert condition_formation("≤ 35 places", "24", "", "") and not condition_formation("≤ 35 places", "40", "", "")
    assert condition_formation("≥ 70", "85", "", "") and not condition_formation("≥ 70", "", "", "")
    assert condition_formation("différent de Publics", "Privés", "", "")
    assert not condition_formation("différent de Publics", "", "", "")  # vide = inconnu
    assert condition_formation("égal à geo_departement", "Finistère", "finistere", "")
    assert condition_formation("égal à la région de geo_departement", "Bretagne", "finistere", "Bretagne")


def test_bonus_domaine_vaut_un_demi():
    from engine.formations_proches import charger_formations
    regles = charger_formations()["regles"]
    assert regles.loc[regles.colonne == "domaines", "poids"].tolist() == [0.5]
    seul_domaine = [r for r in formations_proches(ARTS, n=100_000)
                    if r["raisons"] == ["Dans le domaine de tes métiers"]]
    assert seul_domaine and all(r["score"] == 0.5 for r in seul_domaine)


def test_bonus_apprentissage():
    import pytest
    from engine.formations_proches import charger_formations
    if not (charger_formations()["formations"]["apprentissage"] == "oui").any():
        pytest.skip("Aucune formation « apprentissage = oui » dans data/formations.csv")
    res = formations_proches({**ARTS, "famille_travailler": "Oui"}, n=100_000)
    app = [r for r in res if r["apprentissage"] == "oui"]
    assert app and all("En apprentissage : tu es payé·e pendant tes études" in r["raisons"] for r in app)
