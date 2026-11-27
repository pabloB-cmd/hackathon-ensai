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

# --- metiers.csv : une ligne = un métier (fichier de l'équipe, Axel ; HYPOTHÈSE, aucune source indiquée)
FICHIER_METIERS = "metiers.csv"
M_ID = "id"                           # clé unique
M_NOM = "nom"
M_DOMAINE = "domainId"                # id de domaines.csv (domaine principal)
M_DOMAINE_NOM = "domainNom"
M_DOMAINES_SECONDAIRES = "secondaryDomainIds"  # ids de domaines.csv (souvent un seul ; « | » ou « ; »)
M_TYPES_FORMATIONS = "formationIds"   # types de formation séparés par « | » (ex. but_sd) ; PAS des cod_aff_form
M_SALAIRE = "salaire"                 # texte (ex. « 42 000 € – 52 000 € brut/an »)
M_DESCRIPTION = "description"
M_MARCHE = "marcheActuel"             # texte
M_PREVISION = "previsionFinEtudes"    # texte
SEP_TYPES = "|"

# Colonnes de l'ancien fichier (metiers_onisep.csv, supprimé) ABSENTES de metiers.csv :
# gardées pour que le code les lise si elles reviennent ; absentes → « Information à compléter ».
M_CENTRES = "centres_interet"         # libellés de centres_interet.csv séparés par « | »
M_FORMATIONS = "formations_parcoursup"  # cod_aff_form de formations.csv séparés par « ; »
M_QUOTIDIEN = "quotidien"
M_LIEN = "lien_onisep"
M_DUREE = "ambition_duree"
M_SOURCE = "source"
M_RECRUTEMENT = "projets_recrutement_france_2026"  # France Travail, BMO 2026
M_DIFFICILES = "projets_difficiles_france_2026"    # France Travail, BMO 2026

# --- domaines.csv : les 14 domaines (fichier de l'équipe, HYPOTHÈSE)
FICHIER_DOMAINES = "domaines.csv"
DOM_ID = "id"
DOM_NOM = "nom"
DOM_RIASEC = "codes_riasec"
DOM_EMOJI = "emoji"
DOM_DESCRIPTION = "description"
DOM_METIERS = "metiers"               # exemples séparés par « ; »
# Absentes du nouveau domaines.csv → « Information à compléter » à l'affichage
DOM_SOURCE = "source_url"
DOM_DATE = "date_info"
DOM_ETIQUETTE = "etiquette"

# --- durees_filieres.csv : durée habituelle d'une filière Parcoursup (HYPOTHÈSE, à vérifier par Axel)
FICHIER_DUREES = "durees_filieres.csv"
D_FILIERE = "Fili"
D_DUREE = "duree"
D_ETIQUETTE = "etiquette"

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
