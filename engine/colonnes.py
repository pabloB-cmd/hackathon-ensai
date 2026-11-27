"""Noms des fichiers de data/ et de leurs colonnes, en un seul endroit (voir docs/DONNEES.md).

Si un fichier change de colonnes, on ne modifie que ce fichier.
"""

import pandas as pd

A_COMPLETER = "Information à compléter"  # colonne attendue absente du CSV

# --- formations.csv : une ligne = une formation Parcoursup dans un établissement (RÉEL, Parcoursup 2025)
FICHIER_FORMATIONS = "formations.csv"
F_ID = "cod_aff_form"                 # clé unique
F_LIBELLE = "LIB_FOR_VOE_INS"
F_ETABLISSEMENT = "G_EA_LIB_VX"
F_UAI = "cod_uai"                     # code de l'établissement (plusieurs formations par UAI)
F_VILLE = "ville_etab"
F_DEPARTEMENT = "dep_lib"
F_REGION = "region_etab_aff"
F_FILIERE = "Fili"
F_TAUX_ACCES = "Taux_acces_ens"
F_CAPACITE = "capa_fin"
F_LIEN = "lien_parcoursup"
F_DOMAINES = "domaines"               # ids de domaines.csv séparés par « ; » (HYPOTHÈSE, mots-clés)
F_DOUBLE_CURSUS = "double_cursus"
F_STATUT = "statut_etablissement"
F_APPRENTISSAGE = "apprentissage"
F_INTERNAT = "internat"
F_DISTANCE = "partiellement_a_distance"
F_SPORT = "amenagement_sportif"
F_COUT = "cout_indicatif"

# --- metiers_onisep.csv : une ligne = un métier (RÉEL, Onisep + France Travail)
FICHIER_METIERS = "metiers_onisep.csv"
M_ID = "id_metier"                    # clé unique
M_NOM = "metier"
M_CENTRES = "centres_interet"         # libellés de centres_interet.csv séparés par « | »
M_DOMAINE = "domaine_principal"       # id de domaines.csv
M_FORMATIONS = "formations_parcoursup"  # cod_aff_form de formations.csv séparés par « ; »
M_FILIERES = "filieres_parcoursup"    # valeurs de formations.csv / Fili séparées par « ; »
M_SOURCE = "source"

# --- centres_interet.csv : une ligne = un centre d'intérêt Onisep
FICHIER_CENTRES = "centres_interet.csv"
C_ID = "id_centre"
C_LIBELLE = "centre_interet"

# --- Correspondance réponse du questionnaire -> centre d'intérêt (HYPOTHÈSE de l'équipe).
# Fichier À REFAIRE (absent de data/) : sans lui, pas de classement par centres d'intérêt.
FICHIER_REPONSES_CENTRES = "reponses_vers_centres.csv"
R_CLES = "cle_question"               # clés séparées par « / »
R_REPONSE = "reponse"
R_CENTRE = "id_centre"

SEP_LISTE = ";"
SEP_CENTRES = "|"


def colonnes_ou_a_completer(df: pd.DataFrame, colonnes: list[str]) -> pd.DataFrame:
    """Garde `colonnes` dans cet ordre ; une colonne absente est remplie par A_COMPLETER."""
    df = df.copy()
    for col in colonnes:
        if col not in df.columns:
            df[col] = A_COMPLETER
    return df[colonnes]


def en_liste(texte: str, sep: str = SEP_LISTE) -> list[str]:
    """« a ; b ;; » -> ["a", "b"]."""
    return [x.strip() for x in str(texte).split(sep) if x.strip()]
