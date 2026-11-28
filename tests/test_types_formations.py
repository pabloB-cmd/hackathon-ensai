import pandas as pd

from engine.types_formations import (
    CHEMIN_FORMATIONS, _index_reel, charger_types, formations_des_types, formations_du_type, index_types,
)

FORMATIONS = pd.DataFrame({
    "cod_aff_form": ["1", "2", "3", "4", "5"],
    "Fili": ["BUT", "BUT", "Licence", "Ecole d'Ingénieur", "BTS"],
    "LIB_FOR_VOE_INS": ["BUT - Science des données", "BUT - Informatique", "Licence - Droit",
                        "Formation d'ingénieur Bac + 5", "BTS - Services - Tourisme"],
    "form_lib_voe_acc": ["", "", "", "", ""],
    "fil_lib_voe_acc": ["Science des données", "Informatique", "Droit", "Formation d'ingénieur Bac + 5",
                        "Tourisme"],
    "detail_forma": ["", "", "", "", ""],
    "G_EA_LIB_VX": ["IUT", "IUT", "Université", "École du numérique", "Lycée"],
})
TYPES = pd.DataFrame({
    "type_id": ["but_sd", "licence_droit", "inge_num", "bts_tourisme", "cap_x", "partout"],
    "Fili": ["BUT", "Licence", "Ecole d'Ingénieur", "BTS", "", ""],
    "filiere_exacte": ["Science des données", "droit", "", "", "", ""],
    "mots_cles": ["", "", "numérique", "tourisme", "", "données"],
    "avec_etablissement": ["non", "non", "oui", "non", "non", "non"],
})


def test_regles_filiere_mots_cles_etablissement():
    idx = index_types(TYPES, FORMATIONS)
    assert idx["but_sd"] == ["1"]               # Fili + filière exacte : pas le BUT Informatique
    assert idx["licence_droit"] == ["3"]        # accents/majuscules ignorés
    assert idx["inge_num"] == ["4"]             # mot-clé trouvé dans le nom de l'établissement
    assert idx["bts_tourisme"] == ["5"]
    assert idx["cap_x"] == []                   # tout vide : aucune formation (rien d'inventé)
    assert idx["partout"] == ["1"]              # Fili vide + mot-clé : toutes filières


def test_union_sans_doublon():
    idx = index_types(TYPES, FORMATIONS)
    assert formations_des_types(["but_sd", "partout", "licence_droit"], idx) == ["1", "3"]
    assert formations_du_type("inconnu", idx) == []


def test_table_reelle_couvre_tous_les_types_des_metiers():
    types = charger_types()
    assert types["type_id"].is_unique
    assert (types["etiquette"].str.startswith("HYPOTHÈSE")).all()
    metiers = pd.read_csv(CHEMIN_FORMATIONS.parent / "metiers.csv", dtype=str, keep_default_na=False)
    utilises = set(metiers["formationIds"].str.split("|").explode().str.strip()) - {""}
    assert utilises <= set(types["type_id"])


def test_donnees_reelles_but_sd_et_cap():
    formations = pd.read_csv(CHEMIN_FORMATIONS, dtype=str, keep_default_na=False).set_index("cod_aff_form")
    but_sd = formations.loc[formations_du_type("but_sd")]
    assert len(but_sd) > 0 and (but_sd["Fili"] == "BUT").all()
    assert but_sd["LIB_FOR_VOE_INS"].str.contains("Science des données").all()
    assert formations_du_type("cap_boulanger_patissier") == []
    assert sum(1 for cods in _index_reel().values() if cods) >= 70
