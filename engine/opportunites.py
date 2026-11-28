"""Écran « Mes opportunités » : règles de déclenchement — propriétaire : Pablo.

Logique pure (sans Streamlit). Les dispositifs viennent uniquement de data/dispositifs.csv
(sourcé par Axel) : aucun montant, aucune condition ni aucun lien inventés, aucune recherche
internet. Jamais « tu as droit à » : seulement des pistes à vérifier.
"""

from pathlib import Path

import pandas as pd

from engine.profil import RACINE
from engine.questionnaires.commun import liste
from engine.questionnaires.general import COURT_ALTERNANCE, NE_SAIS_PAS

CHEMIN_DISPOSITIFS = RACINE / "data" / "dispositifs.csv"
COLONNES = ["nom", "type", "pour_qui", "description_courte", "lien_officiel", "date_verification",
            "condition_declenchement", "etiquette"]
A_COMPLETER = "Information à compléter"

# Types de dispositifs (colonne « type » de dispositifs.csv).
BOURSES, MOBILITE, LOGEMENT, ALTERNANCE, EQUIPEMENT = (
    "bourses", "aides_mobilite", "logement", "alternance", "pret_equipement")
CORDEES, EGALITE, TUTORAT, ACCOMPAGNEMENT_SCOLAIRE, MENTORAT, PARCOURSUP = (
    "cordees_reussite", "egalite_chances", "tutorat", "accompagnement_scolaire", "mentorat",
    "accompagnement_parcoursup")
IMMERSIONS, PORTES_OUVERTES, REORIENTATION = "stages_immersions", "portes_ouvertes", "reorientation"

BLOCS = {
    "Aides financières": [BOURSES, MOBILITE, LOGEMENT, ALTERNANCE, EQUIPEMENT],
    "Accompagnement": [CORDEES, EGALITE, MENTORAT, PARCOURSUP, TUTORAT, ACCOMPAGNEMENT_SCOLAIRE],
    "Découvrir avant de choisir": [IMMERSIONS, PORTES_OUVERTES, REORIENTATION],
}

NOMS_TYPES = {
    BOURSES: "bourses", MOBILITE: "aides à la mobilité", LOGEMENT: "logement étudiant",
    ALTERNANCE: "alternance / apprentissage", EQUIPEMENT: "prêt d'équipement",
    CORDEES: "Cordées de la réussite", EGALITE: "égalité des chances", TUTORAT: "tutorat",
    ACCOMPAGNEMENT_SCOLAIRE: "accompagnement scolaire", MENTORAT: "mentorat",
    PARCOURSUP: "aide aux démarches Parcoursup", IMMERSIONS: "stages et immersions",
    PORTES_OUVERTES: "portes ouvertes", REORIENTATION: "règles de réorientation",
}

# (clé, valeurs qui déclenchent, types déclenchés, raison « parce que tu as dit que… »).
# Pour une question à choix multiples, il suffit qu'une des valeurs soit cochée.
REGLES = [
    ("famille_cout", {"Un vrai frein"}, [BOURSES], "le coût des études est un vrai frein"),
    ("famille_cout", {"À surveiller"}, [BOURSES], "le coût des études est à surveiller"),
    ("famille_boursier", {"Oui"}, [BOURSES], "tu es boursier·e"),
    ("famille_boursier", {"Je ne sais pas"}, [BOURSES], "tu ne sais pas si tu es boursier·e"),
    ("ambition_inquietude", {"Le coût"}, [BOURSES], "le coût t'inquiète"),
    ("geo_logement", {"Oui, avec une aide"}, [LOGEMENT, MOBILITE], "tu pourrais te loger loin avec une aide"),
    ("ambition_inquietude", {"Partir loin"}, [LOGEMENT, MOBILITE], "partir loin t'inquiète"),
    ("geo_transports", {"Peu de transports disponibles"}, [MOBILITE], "il y a peu de transports près de chez toi"),
    ("famille_travailler", {"Oui"}, [ALTERNANCE], "tu devras travailler pendant tes études"),
    ("famille_travailler", {"Peut-être"}, [ALTERNANCE], "tu devras peut-être travailler pendant tes études"),
    ("famille_prioritaire", {"Oui"}, [CORDEES, EGALITE], "ton lycée est en éducation ou quartier prioritaire"),
    ("famille_etudes_sup", {"Non"}, [MENTORAT, PARCOURSUP],
     "personne dans ta famille proche n'a fait d'études après le bac"),
    ("famille_aide_demarches", {"Non"}, [MENTORAT, PARCOURSUP], "personne ne peut t'aider pour les démarches"),
    ("ambition_inquietude", {"Mon niveau"}, [TUTORAT, ACCOMPAGNEMENT_SCOLAIRE], "ton niveau t'inquiète"),
    ("ambition_inquietude", {"Me tromper de voie"}, [IMMERSIONS, PORTES_OUVERTES, REORIENTATION],
     "tu as peur de te tromper de voie"),
    ("ambition_inquietude", {"Ne pas savoir quoi faire"}, [IMMERSIONS, PORTES_OUVERTES],
     "tu ne sais pas encore quoi faire"),
    ("ambition_inquietude", {"Manquer de confiance"}, [MENTORAT], "tu manques parfois de confiance"),
    ("famille_equipement", {"Difficilement"}, [EQUIPEMENT],
     "accéder à un ordinateur et à internet est difficile"),
    # Quiz de départ (questions 6 à 15) et bloc « Lieu » (famille_travailler est aussi déduite de remuneration_rapide).
    ("ambition_court_terme", {COURT_ALTERNANCE}, [ALTERNANCE], "tu aimerais être en alternance dans 1 an"),
    ("ambition_court_terme", {NE_SAIS_PAS}, [IMMERSIONS, PORTES_OUVERTES],
     "tu ne sais pas encore ce que tu feras dans 1 an"),
    ("geo_rester_parents", {"Non"}, [LOGEMENT, MOBILITE], "tu ne veux pas forcément rester chez tes parents"),
]


def declencher(reponses: dict) -> dict:
    """{type: [raisons]} dans l'ordre des règles. Réponses vides → {}."""
    resultat = {}
    for cle, valeurs, types, raison in REGLES:
        if valeurs & set(liste(reponses, cle)):
            for t in types:
                raisons = resultat.setdefault(t, [])
                if raison not in raisons:
                    raisons.append(raison)
    return resultat


def noms_types(types) -> list:
    return [NOMS_TYPES.get(t, t) for t in types]


def charger_dispositifs(chemin: Path = CHEMIN_DISPOSITIFS) -> pd.DataFrame:
    """Lit dispositifs.csv ; fichier absent → tableau vide (l'écran affiche un message)."""
    if not Path(chemin).exists():
        return pd.DataFrame(columns=COLONNES)
    df = pd.read_csv(chemin, dtype=str, keep_default_na=False, encoding="utf-8")
    for col in COLONNES:
        if col not in df.columns:
            df[col] = ""
    return df


def pistes_par_bloc(reponses: dict, dispositifs: pd.DataFrame) -> dict:
    """{bloc: [piste]} ; une piste = ligne de dispositifs.csv + « raisons ».

    Les cases vides valent « Information à compléter ». Blocs sans piste omis.
    """
    declenches = declencher(reponses)
    resultat = {}
    for bloc, types in BLOCS.items():
        pistes = []
        for t in types:
            if t not in declenches:
                continue
            for _, ligne in dispositifs[dispositifs["type"] == t].iterrows():
                piste = {col: (str(ligne[col]).strip() or A_COMPLETER) for col in COLONNES}
                piste["raisons"] = declenches[t]
                pistes.append(piste)
        if pistes:
            resultat[bloc] = pistes
    return resultat
