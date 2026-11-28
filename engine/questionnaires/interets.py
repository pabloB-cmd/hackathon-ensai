"""Matières et bonus de domaine — propriétaire : Pablo.

Les questions sont dans engine/questionnaires/general.py (interets_matieres_aimees).
Usage : petit bonus aux domaines du quiz (data/bonus_profil.csv, HYPOTHÈSE) + raisons affichées.
Une matière aimée ET réussie compte plus qu'une matière seulement aimée (interets_matieres_reussies
n'est plus demandée, mais la règle reste valable si la clé est fournie).
"""

from pathlib import Path

import pandas as pd

from engine.profil import RACINE
from engine.questionnaires.commun import en_minuscule, joindre, liste

# 20 matières du lycée et du supérieur. Les 12 premiers libellés sont ceux des règles existantes
# (ne pas les renommer) ; les 8 suivants ont été ajoutés avec leurs règles (HYPOTHÈSE de l'équipe).
MATIERES = ["Maths", "Français", "Histoire-géo", "SES", "SVT", "Physique-chimie", "Philo",
            "Langues", "Informatique / NSI", "Arts", "Musique", "EPS",
            "Droit", "Gestion", "Sciences de l'ingénieur", "Sciences politiques", "Psychologie",
            "Audiovisuel", "Santé", "Environnement"]
# Affichage seulement (la valeur enregistrée reste le libellé ci-dessus).
EMOJIS_MATIERES = {
    "Maths": "📐", "Français": "📖", "Histoire-géo": "🌍", "SES": "📈", "SVT": "🧬", "Physique-chimie": "⚗️",
    "Philo": "🤔", "Langues": "🗣️", "Informatique / NSI": "💻", "Arts": "🎨", "Musique": "🎵", "EPS": "⚽",
    "Droit": "⚖️", "Gestion": "💼", "Sciences de l'ingénieur": "🛠️", "Sciences politiques": "🏛️",
    "Psychologie": "🧠", "Audiovisuel": "🎬", "Santé": "🩺", "Environnement": "🌱",
}
NOMS_MATIERES = {"SES": "SES / Économie"}


def libelle_matiere(matiere: str) -> str:
    """« 📈 SES / Économie » (affichage)."""
    return f"{EMOJIS_MATIERES.get(matiere, '📚')} {NOMS_MATIERES.get(matiere, matiere)}"
# Options des anciens questionnaires, encore présentes dans data/bonus_profil.csv.
LOISIRS = ["Sport", "Musique", "Jeux vidéo", "Dessin", "Lecture", "Écriture",
           "Informatique / programmation", "Cuisine", "Photo / vidéo", "Bricolage", "Mode",
           "Nature / animaux", "Autre"]
ACTIVITES = ["Club sportif", "Association", "Bénévolat", "Délégué de classe", "Job",
             "Conservatoire", "Compétitions", "Aucune"]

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
