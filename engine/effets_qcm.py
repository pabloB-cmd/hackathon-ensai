"""Où agit chaque réponse du quiz de départ (questions 6 à 15) et du bloc « Lieu » — propriétaire : Pablo.

Documentation vérifiée par tests/test_liens_qcm.py : toute clé demandée doit être ici, avec au moins
un effet ; tests/test_parcours_general.py vérifie sur les vraies données que l'ordre change.
M = ordre des métiers, F = ordre des formations / établissements, O = écran « Mes opportunités »,
D = clés du moteur déduites (remuneration_rapide → ambition_duree, famille_travailler),
E = formations équivalentes proposées (engine/questionnaires/lieu.formations_equivalentes),
L = localisation (code postal et commune → département et distance en km, engine/distance.py).
Liens : data/liens_questionnaire_metiers.csv, data/liens_questionnaire_formations.csv,
engine/score_metiers.py, engine/opportunites.py (toutes les règles : HYPOTHÈSE de l'équipe).
Les réponses neutres (« Les deux », « Un mélange des deux », « Ça dépend », « Je ne sais pas »…)
ne changent rien, c'est voulu.
"""

METIERS, FORMATIONS, OPPORTUNITES, DEDUITES, EQUIVALENTES, LOCALISATION = "M", "F", "O", "D", "E", "L"

EFFETS = {
    # Quiz de départ, questions 6 à 15
    "interets_matieres_aimees": {METIERS},
    "matieres_difficiles": {METIERS},
    "perso_pratique_theorie": {METIERS, FORMATIONS},
    "perso_encadrement": {FORMATIONS},
    "perso_seul_groupe": {METIERS},
    "qualite_vie": {METIERS},
    "ambition_court_terme": {METIERS, FORMATIONS, OPPORTUNITES},
    "ambition_long_terme": {METIERS},
    "remuneration_rapide": {DEDUITES, METIERS, FORMATIONS, OPPORTUNITES},
    "famille_cout": {METIERS, FORMATIONS, OPPORTUNITES},
    "famille_boursier": {FORMATIONS, OPPORTUNITES},
    # Bloc « Lieu »
    "geo_code_postal": {LOCALISATION},
    "geo_commune": {LOCALISATION},
    "geo_rester_parents": {FORMATIONS, OPPORTUNITES},
    "geo_autre_region": {FORMATIONS},
    "geo_temps_trajet_max": {FORMATIONS},
    "geo_equivalent_ailleurs": {EQUIVALENTES},
}
