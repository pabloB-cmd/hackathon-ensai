"""Où agit chaque réponse des 5 questionnaires facultatifs — propriétaire : Pablo.

Documentation vérifiée par tests/test_liens_qcm.py : toute clé de QCM doit être ici.
M = ordre des métiers, F = ordre des formations, O = écran « Mes opportunités », N = note affichée.
Liens : data/liens_questionnaire_metiers.csv, data/liens_questionnaire_formations.csv,
engine/score_metiers.py, engine/opportunites.py (toutes les règles : HYPOTHÈSE de l'équipe).
"""

METIERS, FORMATIONS, OPPORTUNITES, NOTE = "M", "F", "O", "N"

EFFETS = {
    # Intérêts
    "interets_matieres_aimees": {METIERS},
    "interets_matieres_reussies": {METIERS},
    "interets_loisirs": {METIERS},
    "interets_activites": {METIERS},
    "interets_sujets": {METIERS},
    "interets_progres": {METIERS},
    # Géographie
    "geo_departement": {METIERS, FORMATIONS},
    "geo_transports": {FORMATIONS, OPPORTUNITES},
    "geo_temps_trajet_max": {FORMATIONS},
    "geo_mobilite": {METIERS, FORMATIONS},
    "geo_logement": {FORMATIONS, OPPORTUNITES},
    # Ressources
    "famille_cout": {METIERS, FORMATIONS, OPPORTUNITES},
    "famille_boursier": {FORMATIONS, OPPORTUNITES},
    "famille_travailler": {METIERS, FORMATIONS, OPPORTUNITES},
    "famille_etudes_sup": {OPPORTUNITES},
    "famille_aide_demarches": {OPPORTUNITES},
    "famille_equipement": {NOTE, OPPORTUNITES},
    "famille_prioritaire": {OPPORTUNITES},
    # Personnalité
    "perso_pratique_theorie": {METIERS, FORMATIONS},
    "perso_encadrement": {FORMATIONS},
    "perso_seul_groupe": {METIERS},
    "perso_social": {METIERS, FORMATIONS, NOTE},
    "perso_rythme": {NOTE},
    "perso_organisation": {METIERS},
    "perso_travail": {FORMATIONS},
    "perso_qualites": {METIERS, NOTE},
    # Ambitions
    "ambition_metiers": {METIERS},
    "ambition_duree": {METIERS, FORMATIONS},
    "ambition_moteur": {METIERS},
    "ambition_court_terme": {METIERS},
    "ambition_long_terme": {METIERS},
    "ambition_inquietude": {FORMATIONS, NOTE, OPPORTUNITES},
}
