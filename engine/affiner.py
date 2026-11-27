"""« Affiner mon profil » : rubriques, statuts et critères de filtrage — propriétaire : Pablo.

Logique pure (sans Streamlit). Les questions sont dans engine/questionnaires/ ; l'ancien écran
« Affiner selon ta situation » est retiré (QUESTIONS gardé pour compatibilité).
Aucune adresse ni aucun revenu demandé.
"""

NE_PAS_REPONDRE = "Je préfère ne pas répondre"

# Les 18 régions françaises (13 en métropole, 5 en outre-mer).
REGIONS = [
    "Auvergne-Rhône-Alpes", "Bourgogne-Franche-Comté", "Bretagne", "Centre-Val de Loire",
    "Corse", "Grand Est", "Hauts-de-France", "Île-de-France", "Normandie",
    "Nouvelle-Aquitaine", "Occitanie", "Pays de la Loire", "Provence-Alpes-Côte d'Azur",
    "Guadeloupe", "Martinique", "Guyane", "La Réunion", "Mayotte",
]

OPTIONS_REGION = REGIONS + [NE_PAS_REPONDRE]
OPTIONS_MOBILITE = ["Oui", "Non", "Ça dépend", NE_PAS_REPONDRE]
OPTIONS_BESOIN_ARGENT = ["Oui", "Un peu", "Non", NE_PAS_REPONDRE]
OPTIONS_SOUTIEN_FAMILLE = ["Oui", "En partie", "Non", NE_PAS_REPONDRE]

QUESTIONS = {
    "region": ("Dans quelle région habites-tu ou voudrais-tu étudier ?", OPTIONS_REGION),
    "mobilite": ("Es-tu prêt·e à changer de ville pour tes études ?", OPTIONS_MOBILITE),
    "besoin_argent": ("As-tu besoin de gagner de l'argent pendant tes études ?", OPTIONS_BESOIN_ARGENT),
    "soutien_famille": ("Ta famille peut-elle te soutenir financièrement ?", OPTIONS_SOUTIEN_FAMILLE),
}


# Rubriques facultatives de la barre latérale « Affiner mon profil ».
SECTIONS_PROFIL = {
    "interets": "Intérêts et passions",
    "geographie": "Environnement géographique",
    "ressources": "Ressources et contraintes",
    "personnalite": "Personnalité et façon d'apprendre",
    "ambitions": "Ambitions et objectifs",
}
A_FAIRE, COMMENCE, TERMINE = "à faire", "commencé", "terminé"
STATUTS = [A_FAIRE, COMMENCE, TERMINE]


def statut_section(etat: dict, id_section: str) -> str:
    """Statut d'une rubrique ; « à faire » si absente ou inconnue."""
    statut = (etat or {}).get(id_section)
    return statut if statut in STATUTS else A_FAIRE


def criteres_filtrage(reponses: dict, questionnaires=None) -> dict:
    """Traduit les réponses en critères pour l'explorateur des formations (HYPOTHÈSE de l'équipe).

    reponses : ancien questionnaire (st.session_state["affiner"], écran retiré, gardé par compatibilité).
    questionnaires : facultatif, dict ou st.session_state avec les clés des 5 questionnaires
    (geo_departement, famille_travailler…). Pas de réponse → aucun filtre.

    - region : région à mettre en avant, ou None ;
    - hors_region_ok : True (prêt à bouger), False (rester dans sa région), None (pas de filtre) ;
    - privilegier_courtes_alternance : besoin d'argent, pas de soutien familial, devoir travailler
      ou 2 ans d'études envisagés.
    Avec questionnaires, en plus : departement, logement_possible (True/False/None),
    duree_max_annees (int ou None), types_favorises (codes Fili), metiers_cites (liste).
    """
    reponses = reponses or {}
    region = reponses.get("region")
    mobilite = reponses.get("mobilite")
    criteres = {
        "region": region if region in REGIONS else None,
        "hors_region_ok": {"Oui": True, "Non": False}.get(mobilite),
        "privilegier_courtes_alternance": (
            reponses.get("besoin_argent") in ("Oui", "Un peu")
            or reponses.get("soutien_famille") == "Non"
        ),
        "etiquette": "HYPOTHÈSE",
    }
    if questionnaires is None:
        return criteres

    from engine.questionnaires import ambitions, geographie, personnalite
    from engine.questionnaires.commun import valeur

    q = questionnaires
    departement = valeur(q, "geo_departement")
    if criteres["region"] is None:
        criteres["region"] = geographie.region_du_departement(departement)
    if criteres["hors_region_ok"] is None:
        criteres["hors_region_ok"] = {
            geographie.PRES: False, geographie.DEPARTEMENT: False, geographie.REGION: False,
            geographie.FRANCE: True, geographie.ETRANGER: True,
        }.get(valeur(q, "geo_mobilite"))
    criteres["privilegier_courtes_alternance"] = bool(
        criteres["privilegier_courtes_alternance"]
        or valeur(q, "famille_travailler") in ("Oui", "Peut-être")
        or ambitions.duree_max(q) == 2
    )
    criteres.update({
        "departement": departement,
        "logement_possible": {"Oui": True, "Oui, avec une aide": True, "Non": False}.get(
            valeur(q, "geo_logement")),
        "duree_max_annees": ambitions.duree_max(q),
        "types_favorises": personnalite.types_favorises(q),
        "metiers_cites": ambitions.metiers_cites(q),
    })
    return criteres
