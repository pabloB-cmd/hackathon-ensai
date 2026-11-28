"""Calcul du profil d'intérêts (RIASEC) et des domaines — propriétaire : Pablo.

Méthode (cahier des charges § 6, étiquette HYPOTHÈSE, pas un test validé) :
- score d'un type = nb de 👍 / nb de cartes de ce type répondues ; un ⏭ compte comme une
  demi-réponse neutre (POIDS_PASSE_VUES au dénominateur, POIDS_PASSE_OUI au numérateur) ;
- score d'un domaine = somme des scores des types de son code, le 1er type compte double.
"""

import random
import re
import unicodedata
from pathlib import Path

import pandas as pd

TYPES_RIASEC = ["R", "I", "A", "S", "E", "C"]
NOMS_TYPES = {
    "R": "Réaliste (concret, manuel, technique)",
    "I": "Investigateur (comprendre, analyser)",
    "A": "Artistique (créer, s'exprimer)",
    "S": "Social (aider, enseigner)",
    "E": "Entreprenant (convaincre, diriger)",
    "C": "Conventionnel (organiser, structurer)",
}

OUI, NON, PASSE = "oui", "non", "passe"

RACINE = Path(__file__).resolve().parent.parent
CHEMIN_CARTES = RACINE / "data" / "cartes.csv"
CHEMIN_DOMAINES = RACINE / "data" / "domaines.csv"
CHEMIN_MOTS_CLES = RACINE / "data" / "mots_cles_domaines.csv"

# Bonus (ou malus) quand un domaine est cité dans les réponses libres. HYPOTHÈSE de l'équipe :
# le score max d'un domaine vaut 4 (code à 3 lettres), 0,5 reste un petit coup de pouce.
BONUS_TEXTE = 0.5
# Bonus max quand toutes les cartes d'un domaine (domaine_exemple) ont reçu 👍. HYPOTHÈSE de l'équipe.
BONUS_CARTES = 0.5

# En dessous de ce nombre de cartes répondues, les résultats sont signalés comme peu fiables
# et le menu « Affiner mon profil » reste verrouillé. HYPOTHÈSE de l'équipe.
SEUIL_FIABLE = 10

# Poids d'un « ⏭ Je ne sais pas ». HYPOTHÈSE de l'équipe (choix de méthode, pas un résultat validé).
# Déblocage du menu : un ⏭ vaut une demi-carte (10 = ex. 8 👍/👎 + 4 ⏭).
POIDS_PASSE_DEBLOCAGE = 0.5
# Score RIASEC : un ⏭ est une demi-réponse neutre (moitié de 0,5) → +0,5 carte vue, +0,25 « oui ».
POIDS_PASSE_VUES = 0.5
POIDS_PASSE_OUI = 0.25


def charger_cartes(chemin=CHEMIN_CARTES) -> pd.DataFrame:
    """Lit cartes.csv (colonnes : id, texte, type_riasec, domaine_exemple)."""
    return pd.read_csv(chemin, dtype=str, encoding="utf-8")


def ordre_cartes(cartes: pd.DataFrame, graine=None) -> list:
    """Ordre mélangé mais équilibré des id de cartes.

    Les cartes sont mélangées à l'intérieur de chaque type, puis tirées par tours :
    à chaque tour, une carte de chaque type encore disponible, dans un ordre de types
    lui-même mélangé. Les 6 premières cartes couvrent donc les 6 types.
    """
    hasard = random.Random(graine)
    piles = {}
    for id_carte, t in zip(cartes["id"], cartes["type_riasec"]):
        piles.setdefault(t, []).append(id_carte)
    for pile in piles.values():
        hasard.shuffle(pile)
    ordre = []
    while any(piles.values()):
        types = [t for t, pile in piles.items() if pile]
        hasard.shuffle(types)
        ordre += [piles[t].pop() for t in types]
    return ordre


def cartes_comptees(reponses: dict) -> float:
    """Nombre de cartes pour le déblocage : 👍/👎 = 1, ⏭ = POIDS_PASSE_DEBLOCAGE."""
    return sum(POIDS_PASSE_DEBLOCAGE if r == PASSE else 1 for r in reponses.values())


def menu_debloque(presentation_finie: bool, nb_cartes: float) -> bool:
    """Questionnaires et opportunités accessibles après la présentation et SEUIL_FIABLE cartes
    (nb_cartes = cartes_comptees(reponses))."""
    return bool(presentation_finie) and nb_cartes >= SEUIL_FIABLE


def calculer_scores(reponses: dict, cartes: pd.DataFrame) -> dict:
    """reponses : {id_carte: "oui" | "non" | "passe"}.

    Renvoie {type: score entre 0 et 1}. 👍 = 1 vue et 1 oui, 👎 = 1 vue,
    ⏭ = POIDS_PASSE_VUES vue et POIDS_PASSE_OUI oui. Un type sans aucune
    réponse est absent du résultat (on n'invente pas de 0).
    """
    type_par_carte = dict(zip(cartes["id"], cartes["type_riasec"]))
    oui = {t: 0.0 for t in TYPES_RIASEC}
    montres = {t: 0.0 for t in TYPES_RIASEC}
    for id_carte, reponse in reponses.items():
        t = type_par_carte.get(id_carte)
        if t is None:
            continue
        if reponse == PASSE:
            montres[t] += POIDS_PASSE_VUES
            oui[t] += POIDS_PASSE_OUI
        else:
            montres[t] += 1
            if reponse == OUI:
                oui[t] += 1
    return {t: oui[t] / montres[t] for t in TYPES_RIASEC if montres[t] > 0}


def bonus_cartes(reponses: dict, cartes: pd.DataFrame) -> dict:
    """Bonus par domaine selon les 👍 sur SES cartes (colonne domaine_exemple). HYPOTHÈSE de l'équipe.

    bonus = BONUS_CARTES × (👍 sur les cartes du domaine / cartes du domaine répondues), avec les
    mêmes poids que calculer_scores pour un ⏭. Sert à départager deux domaines au même code RIASEC
    (ex. nature_ressources et ingenierie_industrie, tous deux RIE). Renvoie {id_domaine: bonus > 0}.
    """
    oui, montres = {}, {}
    for id_carte, domaine in zip(cartes["id"], cartes["domaine_exemple"]):
        reponse = reponses.get(id_carte)
        if reponse is None:
            continue
        if reponse == PASSE:
            montres[domaine] = montres.get(domaine, 0.0) + POIDS_PASSE_VUES
            oui[domaine] = oui.get(domaine, 0.0) + POIDS_PASSE_OUI
        else:
            montres[domaine] = montres.get(domaine, 0.0) + 1
            oui[domaine] = oui.get(domaine, 0.0) + (1 if reponse == OUI else 0)
    return {d: BONUS_CARTES * oui[d] / montres[d] for d in montres if oui.get(d, 0) > 0}


def score_domaine(scores: dict, codes_riasec: str) -> float:
    """Ex. codes "IC" → 2 × score(I) + score(C). Type sans score → 0."""
    total = 0.0
    for i, t in enumerate(codes_riasec):
        poids = 2 if i == 0 else 1
        total += poids * scores.get(t, 0.0)
    return total


def charger_domaines(chemin=CHEMIN_DOMAINES) -> pd.DataFrame:
    """Lit domaines.csv (colonnes : id, nom, codes_riasec, emoji, description, metiers ; voir engine/colonnes.py)."""
    return pd.read_csv(chemin, dtype=str, encoding="utf-8", keep_default_na=False)


def charger_mots_cles(chemin=CHEMIN_MOTS_CLES) -> dict:
    """Lit mots_cles_domaines.csv → {id_domaine: [mots-clés]}."""
    df = pd.read_csv(chemin, dtype=str, encoding="utf-8", keep_default_na=False)
    return {
        row["domaine"]: [m.strip() for m in row["mots_cles"].split(";") if m.strip()]
        for _, row in df.iterrows()
    }


def normaliser(texte: str) -> str:
    """Minuscules, sans accents, apostrophes typographiques remplacées."""
    texte = (texte or "").lower().replace("’", "'")
    decompose = unicodedata.normalize("NFD", texte)
    return "".join(c for c in decompose if not unicodedata.combining(c))


def detecter_domaines(texte: str, mots_cles: dict) -> dict:
    """{id_domaine: [mots-clés trouvés]} dans un texte libre.

    Recherche par mot entier (« pass » ne trouve pas « passionné »), sans tenir
    compte des accents ni des majuscules ; un « s » final est toléré (droit → droits).
    """
    texte_n = normaliser(texte)
    trouves = {}
    if not texte_n.strip():
        return trouves
    for domaine, mots in mots_cles.items():
        for mot in mots:
            motif = r"(?<!\w)" + re.escape(normaliser(mot)) + r"s?(?!\w)"
            if re.search(motif, texte_n):
                trouves.setdefault(domaine, []).append(mot)
    return trouves


def ajustements_texte(textes_positifs: list, texte_negatif: str, mots_cles: dict) -> dict:
    """Bonus/malus par domaine à partir des réponses libres (HYPOTHÈSE de l'équipe).

    Domaine cité dans un texte positif : +BONUS_TEXTE (une seule fois) ;
    cité dans le texte négatif : −BONUS_TEXTE (une seule fois).
    Renvoie {id_domaine: {"bonus": float, "positifs": [mots], "negatifs": [mots]}}.
    """
    resultat = {}
    positifs = {}
    for texte in textes_positifs:
        for domaine, mots in detecter_domaines(texte, mots_cles).items():
            positifs.setdefault(domaine, [])
            positifs[domaine] += [m for m in mots if m not in positifs[domaine]]
    negatifs = detecter_domaines(texte_negatif, mots_cles)
    for domaine in set(positifs) | set(negatifs):
        bonus = (BONUS_TEXTE if domaine in positifs else 0.0) - (BONUS_TEXTE if domaine in negatifs else 0.0)
        resultat[domaine] = {
            "bonus": bonus,
            "positifs": positifs.get(domaine, []),
            "negatifs": negatifs.get(domaine, []),
        }
    return resultat


def meilleurs_domaines(scores: dict, domaines: pd.DataFrame, n: int = 3,
                       ajustements: dict | None = None) -> pd.DataFrame:
    """Renvoie au plus n domaines au score > 0, du meilleur au moins bon (colonne score ajoutée).

    Un domaine à 0 n'est jamais proposé : sans 👍 (ni texte positif), pas de piste.
    ajustements : résultat de ajustements_texte, ajouté au score avant le tri.
    """
    ajustements = ajustements or {}
    resultat = domaines.copy()
    if resultat.empty:
        return resultat.assign(score=pd.Series(dtype=float))
    resultat["score"] = resultat.apply(
        lambda d: score_domaine(scores, d["codes_riasec"])
        + ajustements.get(d["id"], {}).get("bonus", 0.0),
        axis=1,
    )
    resultat = resultat[resultat["score"] > 0]
    return resultat.sort_values("score", ascending=False, kind="stable").head(n)


def rang_texte(n: int) -> str:
    """1 → « 1er », 2 → « 2e », 3 → « 3e »…"""
    return "1er" if n == 1 else f"{n}e"


def expliquer_domaine(id_domaine: str, codes_riasec: str, reponses: dict,
                      cartes: pd.DataFrame, max_raisons: int = 3) -> list:
    """Textes des cartes 👍 qui expliquent un domaine.

    Retient les cartes aimées dont le type fait partie du code du domaine.
    Ordre : d'abord celles qu'Axel a rattachées à ce domaine (domaine_exemple),
    puis selon la place du type dans le code (1er type d'abord).
    """
    aimees = cartes[cartes["id"].map(reponses.get) == OUI]
    aimees = aimees[aimees["type_riasec"].apply(lambda t: t in codes_riasec)]
    if aimees.empty:
        return []
    ordre = aimees.assign(
        _autre_domaine=(aimees["domaine_exemple"] != id_domaine).astype(int),
        _rang_type=aimees["type_riasec"].apply(codes_riasec.index),
    ).sort_values(["_autre_domaine", "_rang_type"], kind="stable")
    return ordre["texte"].head(max_raisons).tolist()
