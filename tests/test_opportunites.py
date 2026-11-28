import pytest

from engine import opportunites as o

# (réponses, types qui doivent apparaître) — une ligne par règle de déclenchement.
CAS = [
    ({"famille_cout": "Un vrai frein"}, {o.BOURSES}),
    ({"famille_boursier": "Oui"}, {o.BOURSES}),
    ({"famille_boursier": "Je ne sais pas"}, {o.BOURSES}),
    ({"ambition_inquietude": ["Le coût"]}, {o.BOURSES}),
    ({"geo_logement": "Oui, avec une aide"}, {o.LOGEMENT, o.MOBILITE}),
    ({"ambition_inquietude": ["Partir loin"]}, {o.LOGEMENT, o.MOBILITE}),
    ({"geo_transports": ["Peu de transports disponibles"]}, {o.MOBILITE}),
    ({"famille_travailler": "Oui"}, {o.ALTERNANCE}),
    ({"famille_travailler": "Peut-être"}, {o.ALTERNANCE}),
    ({"famille_prioritaire": "Oui"}, {o.CORDEES, o.EGALITE}),
    ({"famille_etudes_sup": "Non"}, {o.MENTORAT, o.PARCOURSUP}),
    ({"famille_aide_demarches": "Non"}, {o.MENTORAT, o.PARCOURSUP}),
    ({"ambition_inquietude": ["Mon niveau"]}, {o.TUTORAT, o.ACCOMPAGNEMENT_SCOLAIRE}),
    ({"ambition_inquietude": ["Me tromper de voie"]}, {o.IMMERSIONS, o.PORTES_OUVERTES, o.REORIENTATION}),
    ({"ambition_inquietude": ["Ne pas savoir quoi faire"]}, {o.IMMERSIONS, o.PORTES_OUVERTES}),
    ({"ambition_inquietude": ["Manquer de confiance"]}, {o.MENTORAT}),
    ({"famille_equipement": "Difficilement"}, {o.EQUIPEMENT}),
]


@pytest.mark.parametrize("reponses, attendus", CAS)
def test_chaque_regle_declenche_les_bonnes_pistes(reponses, attendus):
    declenches = o.declencher(reponses)
    assert set(declenches) == attendus
    assert all(raisons for raisons in declenches.values())


@pytest.mark.parametrize("reponses", [
    {}, None, {"famille_cout": None, "ambition_inquietude": []},
    {"famille_cout": "Pas un problème", "famille_boursier": "Non", "famille_travailler": "Non",
     "famille_prioritaire": "Non", "famille_equipement": "Oui, chez moi",
     "ambition_inquietude": ["Rien de particulier"]},
])
def test_aucune_piste_sans_raison(reponses):
    assert o.declencher(reponses) == {}
    assert o.pistes_par_bloc(reponses, o.charger_dispositifs()) == {}


def test_dispositifs_csv_couvre_tous_les_types():
    df = o.charger_dispositifs()
    assert list(df.columns)[:7] == o.COLONNES[:7]
    tous = {t for types in o.BLOCS.values() for t in types}
    assert tous <= set(df["type"])
    assert set(df["type"]) <= tous
    texte = " ".join(df.astype(str).values.ravel()).lower()
    assert "droit à" not in texte and "€" not in texte


def test_pistes_groupees_en_trois_blocs_avec_raison_et_a_completer():
    reponses = {"famille_cout": "Un vrai frein", "famille_aide_demarches": "Non",
                "ambition_inquietude": ["Me tromper de voie"]}
    blocs = o.pistes_par_bloc(reponses, o.charger_dispositifs())
    assert list(blocs) == ["Aides financières", "Accompagnement", "Découvrir avant de choisir"]
    piste = blocs["Aides financières"][0]
    assert piste["raisons"] == ["le coût des études est un vrai frein"]
    assert piste["lien_officiel"] == o.A_COMPLETER  # lien vide → jamais inventé


def test_fichier_absent_ne_plante_pas(tmp_path):
    df = o.charger_dispositifs(tmp_path / "absent.csv")
    assert df.empty
    assert o.pistes_par_bloc({"famille_cout": "Un vrai frein"}, df) == {}
