"""Questionnaire 1 — Intérêts et passions — propriétaire : Pablo.

Objectif : repérer des aptitudes et des envies qui ne se voient pas forcément à l'école.
Usage : petit bonus aux domaines du quiz (data/bonus_profil.csv, HYPOTHÈSE) + raisons affichées.
Une matière aimée ET réussie compte plus qu'une matière seulement aimée.
"""

from pathlib import Path

import pandas as pd

from engine.profil import RACINE, charger_domaines
from engine.questionnaires.commun import (
    DUREE, MULTI, TEXTE, en_minuscule, joindre, liste, question, texte,
)

ID = "interets"
TITRE = "Intérêts et passions"
OBJECTIF = "Repérer ce qui te plaît et ce que tu réussis, même en dehors de l'école."

MATIERES = ["Maths", "Français", "Histoire-géo", "SES", "SVT", "Physique-chimie", "Philo",
            "Langues", "Informatique / NSI", "Arts", "Musique", "EPS", "Autre"]
LOISIRS = ["Sport", "Musique", "Jeux vidéo", "Dessin", "Lecture", "Écriture",
           "Informatique / programmation", "Cuisine", "Photo / vidéo", "Bricolage", "Mode",
           "Nature / animaux", "Autre"]
ACTIVITES = ["Club sportif", "Association", "Bénévolat", "Délégué de classe", "Job",
             "Conservatoire", "Compétitions", "Aucune"]

QUESTIONS = [
    question("interets_matieres_aimees", "Quelles matières aimes-tu ?", MULTI,
             "Ce que tu aimes apprendre aujourd'hui donne des indices sur les domaines qui pourraient te plaire.",
             MATIERES),
    question("interets_matieres_reussies", "Dans quelles matières as-tu de bonnes notes ?", MULTI,
             "Une matière que tu aimes et où tu réussis compte un peu plus dans tes pistes. "
             "On ne demande aucune note précise.", MATIERES),
    question("interets_loisirs", "Tes hobbies ?", MULTI,
             "Tes loisirs montrent des envies et des savoir-faire que l'école ne voit pas toujours.", LOISIRS),
    question("interets_activites", "Tes activités en dehors des cours ?", MULTI,
             "Un engagement (club, association, job…) en dit long sur ce qui te motive.", ACTIVITES),
    question("interets_sujets", "Sur quels sujets aimes-tu apprendre par toi-même (vidéos, articles…) ?", TEXTE,
             "Si un mot correspond à un domaine (ex. « médecine », « droit », « design »), "
             "ce domaine reçoit un petit coup de pouce."),
    question("interets_progres", "Quelle activité te donne le plus envie de progresser ?", TEXTE,
             "L'envie de progresser est souvent un bon guide pour choisir un domaine."),
]

CHEMIN_BONUS = RACINE / "data" / "bonus_profil.csv"
# Bonus total maximal par domaine (HYPOTHÈSE de l'équipe : le score max d'un domaine vaut 4).
BONUS_MAX = 1.0
# Poids (HYPOTHÈSE) : aimée + réussie = ×2, aimée seule = ×1, réussie seule = ×0,5.
POIDS_AIMEE_REUSSIE, POIDS_AIMEE, POIDS_REUSSIE = 2.0, 1.0, 0.5


def charger_bonus(chemin: Path = CHEMIN_BONUS) -> pd.DataFrame:
    """Lit bonus_profil.csv (reponse, domaine, bonus, etiquette). Fichier absent → vide."""
    colonnes = ["reponse", "domaine", "bonus", "etiquette"]
    if not Path(chemin).exists():
        return pd.DataFrame(columns=colonnes)
    df = pd.read_csv(chemin, dtype=str, keep_default_na=False, encoding="utf-8")
    df["bonus"] = pd.to_numeric(df["bonus"], errors="coerce").fillna(0.0)
    return df


def bonus_domaines(reponses: dict, table: pd.DataFrame) -> dict:
    """{id_domaine: {"bonus": float, "raisons": [texte]}} à partir des réponses (HYPOTHÈSE).

    Réponses vides → {} (aucun bonus).
    """
    aimees = set(liste(reponses, "interets_matieres_aimees"))
    reussies = set(liste(reponses, "interets_matieres_reussies"))
    # (réponse, poids, fragment de raison)
    elements = []
    for m in MATIERES:
        if m in aimees and m in reussies:
            elements.append((m, POIDS_AIMEE_REUSSIE, f"tu aimes {m} et tu y as de bonnes notes"))
        elif m in aimees:
            elements.append((m, POIDS_AIMEE, f"tu aimes {m}"))
        elif m in reussies:
            elements.append((m, POIDS_REUSSIE, f"tu as de bonnes notes en {m}"))
    for l in liste(reponses, "interets_loisirs"):
        elements.append((l, 1.0, f"loisir : {en_minuscule(l)}"))
    for a in liste(reponses, "interets_activites"):
        elements.append((a, 1.0, f"activité : {en_minuscule(a)}"))

    resultat = {}
    for reponse, poids, fragment in elements:
        for _, ligne in table[table["reponse"] == reponse].iterrows():
            d = resultat.setdefault(ligne["domaine"], {"bonus": 0.0, "raisons": []})
            d["bonus"] += poids * float(ligne["bonus"])
            if fragment not in d["raisons"]:
                d["raisons"].append(fragment)
    for d in resultat.values():
        d["bonus"] = min(d["bonus"], BONUS_MAX)
        d["raisons"] = [f"Tu as dit : {joindre(d['raisons'])}"]
    return {k: v for k, v in resultat.items() if v["bonus"] > 0}


def resume(reponses: dict) -> dict:
    retient, change = [], []
    aimees = liste(reponses, "interets_matieres_aimees")
    reussies = liste(reponses, "interets_matieres_reussies")
    deux = [m for m in aimees if m in reussies]
    if aimees:
        retient.append(f"Tu aimes : {joindre(aimees)}.")
    if deux:
        retient.append(f"Tu réussis aussi dans ce que tu aimes : {joindre(deux)}.")
    loisirs_activites = liste(reponses, "interets_loisirs") + [
        a for a in liste(reponses, "interets_activites") if a != "Aucune"]
    if loisirs_activites:
        retient.append(f"En dehors des cours : {joindre(en_minuscule(x) for x in loisirs_activites)}.")
    for cle, debut in [("interets_sujets", "Tu apprends par toi-même sur"),
                       ("interets_progres", "Tu as envie de progresser en")]:
        if texte(reponses, cle):
            retient.append(f"{debut} : « {texte(reponses, cle)} ».")

    bonus = bonus_domaines(reponses, charger_bonus())
    if bonus:
        noms = dict(zip(charger_domaines()["id"], charger_domaines()["nom"]))
        ordre = sorted(bonus.items(), key=lambda kv: -kv[1]["bonus"])
        change.append("Petit coup de pouce (HYPOTHÈSE) à : "
                      + joindre(f"{noms.get(d, d)} (+{v['bonus']:g})" for d, v in ordre) + ".")
        change.append("Ces raisons s'affichent sous les domaines concernés dans tes pistes.")
    if texte(reponses, "interets_sujets") or texte(reponses, "interets_progres"):
        change.append("Si tes textes contiennent un mot-clé de domaine, ce domaine monte un peu.")
    if not retient:
        retient.append("Tu n'as encore rien indiqué : c'est facultatif.")
    if not change:
        change.append("Rien ne change : tes pistes restent celles du quiz.")
    return {"retient": retient, "change": change}
