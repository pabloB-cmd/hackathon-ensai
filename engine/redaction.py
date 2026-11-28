"""Textes rédigés de la fiche métier — propriétaire : Charles.

- presentation_courte : 2 à 3 phrases de la description (fichier métiers de l'équipe), jamais coupées.
- pourquoi_ca_plairait : les raisons calculées par le moteur de Pablo (engine/score_metiers.classer),
  réécrites en phrases (« Maths → … » devient une phrase). Rien n'est inventé : chaque phrase vient
  d'une raison du moteur. Méthode de l'équipe (HYPOTHÈSE).
- salaires : salaire débutant (metiers.csv) et, s'il existe, salaire avec de l'expérience ou estimation
  dans data/salaires_a_verifier.csv (« estimation, à vérifier par Axel »).
"""

import re
from functools import lru_cache

import pandas as pd

from engine.parcours import phrases
from engine.profil import RACINE

CHEMIN_SALAIRES = RACINE / "data" / "salaires_a_verifier.csv"
LONGUEUR_PRESENTATION = 450  # ≈ 5 lignes à l'écran
NB_RAISONS = 4


def presentation_courte(description) -> str:
    """Phrases entières de la description jusqu'à ≈ 5 lignes ; vide → ""."""
    texte = ""
    for p in phrases(description, 5):
        if texte and len(texte) + len(p) + 1 > LONGUEUR_PRESENTATION:
            break
        texte = f"{texte} {p}".strip()
    return texte


def _nettoyer(raison: str) -> str:
    r = re.sub(r"\s*\(HYPOTHÈSE[^)]*\)", "", str(raison)).strip()
    return r.rstrip(".")


def _phrase(raison: str) -> str:
    r = _nettoyer(raison)
    m = re.match(r"Tes 👍 du quiz vont vers les intérêts « (.+) » de ce métier", r)
    if m:
        return (f"Dans le swipe, tu as surtout aimé des situations de type {m.group(1).lower()}, "
                "et ce sont justement les intérêts de ce métier.")
    m = re.match(r"(.+?) → (.+)", r)
    if m:
        return f"Tu aimes {m.group(1).strip().lower()}, et ce métier attire souvent ceux qui se disent « {m.group(2).strip()} »."
    m = re.match(r"(.+?) \(tu as répondu « (.+) »\)$", r)
    if m:
        debut = m.group(1).strip()
        return f"Tu as répondu « {m.group(2)} » : {debut[:1].lower() + debut[1:]}."
    return f"{r[:1].upper() + r[1:]}."


def pourquoi_ca_plairait(raisons: list[str]) -> str:
    """Un paragraphe rédigé à partir des raisons du moteur ; aucune raison → ""."""
    vues, morceaux = set(), []
    for r in raisons or []:
        p = _phrase(r)
        if p not in vues:
            vues.add(p)
            morceaux.append(p)
        if len(morceaux) == NB_RAISONS:
            break
    return " ".join(morceaux)


@lru_cache(maxsize=1)
def _salaires_a_verifier() -> dict:
    if not CHEMIN_SALAIRES.exists():
        return {}
    df = pd.read_csv(CHEMIN_SALAIRES, dtype=str, keep_default_na=False, encoding="utf-8")
    return {r["id_metier"]: r for _, r in df.iterrows()}


def salaires(id_metier: str, salaire_debutant: str) -> list[tuple[str, str, bool]]:
    """[(titre, valeur, estimation ?)] : début de carrière, puis avec de l'expérience s'il est connu."""
    estime = _salaires_a_verifier().get(id_metier, {})
    resultat = []
    debut = str(salaire_debutant or "").strip()
    if debut:
        resultat.append(("Début de carrière", debut, False))
    elif estime.get("salaire_debutant"):
        resultat.append(("Début de carrière", estime["salaire_debutant"], True))
    if estime.get("salaire_experience"):
        resultat.append(("Avec de l'expérience", estime["salaire_experience"], True))
    return resultat
