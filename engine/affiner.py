"""Questionnaire facultatif « Affiner selon ta situation » — propriétaire : Pablo.

Logique pure (sans Streamlit). Les réponses restent dans st.session_state et servent
seulement à filtrer les formations (CdC § 3.C). Aucune adresse ni aucun revenu demandé.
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


def criteres_filtrage(reponses: dict) -> dict:
    """Traduit les réponses en critères pour l'explorateur des formations (HYPOTHÈSE de l'équipe).

    « Je préfère ne pas répondre » ou pas de réponse → aucun filtre.
    - region : région à mettre en avant, ou None ;
    - hors_region_ok : True (prêt à bouger), False (rester dans sa région), None (pas de filtre) ;
    - privilegier_courtes_alternance : besoin d'argent (oui / un peu) ou pas de soutien familial.
    """
    region = reponses.get("region")
    mobilite = reponses.get("mobilite")
    return {
        "region": region if region in REGIONS else None,
        "hors_region_ok": {"Oui": True, "Non": False}.get(mobilite),
        "privilegier_courtes_alternance": (
            reponses.get("besoin_argent") in ("Oui", "Un peu")
            or reponses.get("soutien_famille") == "Non"
        ),
        "etiquette": "HYPOTHÈSE",
    }
