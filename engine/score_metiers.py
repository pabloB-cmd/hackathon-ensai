"""Score des métiers d'un domaine (écran « Métiers du domaine ») — propriétaire : Pablo.

Méthode de l'équipe (HYPOTHÈSE, pas un verdict) : chaque critère ci-dessous ajoute des points
et une raison ; la raison qui pèse le plus devient la ligne « Pourquoi » de la carte.
- profil swipe (RIASEC) comparé aux codes du domaine principal (et, à moitié, du secondaire) ;
- matières aimées (interets_matieres_aimees) : bonus de domaine (data/bonus_profil.csv) ;
- motivations : ambition_long_terme « Bien gagner ma vie » (salaire) et « Avoir un emploi stable »
  (marché) ; ambition_moteur (plus demandée) : lettres RIASEC, salaire, marché ;
- durée envisagée (ambition_duree, déduite de remuneration_rapide) comparée aux formations du métier ;
- alternance (famille_travailler, déduite de remuneration_rapide ; famille_cout) : formations en apprentissage ;
- département (geo_departement, bloc Lieu) : formations dans le département ;
- façon d'apprendre (perso_pratique_theorie) : filières concrètes ou théoriques ;
- métier cité (ambition_metiers) ;
- continuité (ajout Charles) : formation en cours ou diplôme obtenu précisé au démarrage
  (engine/precisions.py) parmi les formations reliées au métier — pas pour la formation en cours
  si l'objectif est « Me réorienter » ;
- liens de data/liens_questionnaire_metiers.csv (matières aimées ou difficiles, seul/en groupe,
  qualité de vie, objectifs à 1 an et 10 ans…), appliqués aux colonnes déduites par
  scripts/enrichir_metiers.py (HYPOTHÈSE). Un score négatif (matières difficiles) fait descendre le métier.
Salaire et marché : texte du fichier métiers de l'équipe (HYPOTHÈSE). Formations, apprentissage,
départements : Parcoursup 2025 (RÉEL), reliées au métier par data/types_formations.csv (HYPOTHÈSE).
"""

import re
from functools import lru_cache

import pandas as pd

from engine.metiers import mot_present, mots_du_texte, normaliser_choix
from engine.parcours import charger_durees
from engine.profil import NOMS_TYPES, score_domaine
from engine.questionnaires import ambitions as q_ambitions, interets as q_interets
from engine.questionnaires.commun import liste, valeur
from engine.questionnaires.general import LONG_SALAIRE, LONG_STABILITE
from engine.questionnaires.personnalite import PRATIQUE, THEORIE
from engine.types_formations import CHEMIN_FORMATIONS, formations_des_types

# Poids (HYPOTHÈSE de l'équipe).
POIDS_RIASEC = 3.0
POIDS_INTERETS = 1.0
POIDS_MOTEUR = 0.5
POIDS_SALAIRE = 1.0
POIDS_STABILITE = 0.5
POIDS_DUREE = 0.75
POIDS_ALTERNANCE = 0.75
POIDS_PROXIMITE = 0.5
POIDS_PRATIQUE = 0.5
POIDS_CITE = 3.0
POIDS_LIENS = 0.5  # par point des liens de liens_questionnaire_metiers.csv
POIDS_CONTINUITE = 0.5  # formation suivie parmi celles qui mènent au métier

MOTEURS_RIASEC = {"Aider les autres": "S", "Être utile à la société": "S", "Créer": "A",
                  "Entreprendre": "E", "Comprendre le monde": "I"}
MOTEUR_SALAIRE, MOTEUR_STABILITE = "Bien gagner ma vie", "La stabilité"
LONG_TERME_VERS_MOTEUR = {LONG_SALAIRE: MOTEUR_SALAIRE, LONG_STABILITE: MOTEUR_STABILITE}
MOTS_STABILITE = ["pénurie", "forte demande", "demande soutenue", "très recherché"]
ALTERNANCE_TRAVAILLER = {"Oui", "Peut-être"}
ALTERNANCE_COUT = "Un vrai frein"
FILIERES_CONCRETES = {"BTS", "BUT"}
FILIERES_THEORIQUES = {"Licence", "CPGE"}
# Prépas : leur durée n'est pas celle des études jusqu'au métier → pas utilisées pour la durée.
FILIERES_PREPARATOIRES = {"CPGE", "PASS"}
DEBUT_RAISON_QUIZ = "Tes 👍 du quiz"
SALAIRE_MIN_PLAUSIBLE = 1000  # en dessous (ex. « 0 € au lancement »), le salaire n'est pas utilisé


def salaire_bas(texte) -> int | None:
    """Bas de la fourchette en €/an : « 42 000 € – 52 000 € brut/an » → 42000 ; illisible → None."""
    m = re.search(r"(\d[\d\s  ]*)\s*€", str(texte or ""))
    if not m:
        return None
    valeur = int(re.sub(r"\D", "", m.group(1)))
    return valeur if valeur >= SALAIRE_MIN_PLAUSIBLE else None


def annees(duree: str) -> int | None:
    """« 3 ans » → 3 ; texte non chiffré simple (« 1 an, puis… », vide) → None."""
    m = re.fullmatch(r"\s*(\d+)\s*ans?\s*", str(duree or ""))
    return int(m.group(1)) if m else None


@lru_cache(maxsize=None)
def _formations() -> pd.DataFrame:
    return pd.read_csv(CHEMIN_FORMATIONS, dtype=str, keep_default_na=False, encoding="utf-8",
                       usecols=["cod_aff_form", "Fili", "apprentissage", "dep_lib"]).set_index("cod_aff_form")


def infos_formations(types: list[str], formations: pd.DataFrame | None = None,
                     index: dict | None = None, durees: dict | None = None) -> dict:
    """Résumé des formations Parcoursup reliées aux types d'un métier."""
    formations = _formations() if formations is None else formations
    durees = charger_durees() if durees is None else durees
    cods = [c for c in formations_des_types(types, index) if c in formations.index]
    f = formations.loc[cods]
    filis = set(f["Fili"])
    par_fili = {fi: annees(durees.get(fi, ("", ""))[0]) for fi in filis - FILIERES_PREPARATOIRES}
    connues = {fi: a for fi, a in par_fili.items() if a is not None}
    duree_min = min(connues.values()) if connues else None
    return {
        "cods": set(f.index),
        "nb": len(f),
        "apprentissage": int((f["apprentissage"].str.lower() == "oui").sum()),
        "departements": f["dep_lib"].map(normaliser_choix).value_counts().to_dict(),
        "filis": filis,
        "duree_min": duree_min,
        "filis_duree_min": sorted(fi for fi, a in connues.items() if a == duree_min),
    }


def _pluriel(n: int, mot: str) -> str:
    return f"{n} {mot}{'s' if n > 1 else ''}"


def _codes(id_domaine: str, codes_domaines: dict) -> str:
    return codes_domaines.get(id_domaine, "")


def criteres_metier(metier: dict, infos: dict, reponses: dict, scores_swipe: dict,
                    codes_domaines: dict, bonus_interets: dict, rang_salaire: float | None,
                    suivies: list | None = None) -> list:
    """[(points, raison)] pour un métier (points négatifs = note de vigilance)."""
    criteres = []
    principal = metier.get("domaine_principal", "")
    secondaires = metier.get("domaines_secondaires", [])

    # Profil swipe
    if any(v > 0 for v in scores_swipe.values()):
        def normalise(codes):
            return score_domaine(scores_swipe, codes) / (len(codes) + 1) if codes else 0.0
        part = normalise(_codes(principal, codes_domaines))
        part += 0.5 * max([normalise(_codes(d, codes_domaines)) for d in secondaires] or [0.0])
        if part > 0:
            codes = _codes(principal, codes_domaines) + "".join(_codes(d, codes_domaines) for d in secondaires)
            forts = [t for t in dict.fromkeys(codes) if scores_swipe.get(t, 0) >= 0.5]
            noms = ", ".join(NOMS_TYPES[t].split(" (")[0] for t in forts)
            texte = (f"{DEBUT_RAISON_QUIZ} vont vers les intérêts « {noms} » de ce métier" if noms
                     else f"{DEBUT_RAISON_QUIZ} rejoignent un peu les intérêts de ce métier")
            criteres.append((POIDS_RIASEC * part, texte))

    # Intérêts (questionnaire)
    bonus = bonus_interets.get(principal)
    if bonus:
        criteres.append((POIDS_INTERETS * bonus["bonus"], bonus["raisons"][0]))

    moteurs = set(liste(reponses, "ambition_moteur")) | {
        LONG_TERME_VERS_MOTEUR[x] for x in liste(reponses, "ambition_long_terme") if x in LONG_TERME_VERS_MOTEUR}
    codes_metier = _codes(principal, codes_domaines) + "".join(_codes(d, codes_domaines) for d in secondaires)
    for moteur in sorted(moteurs):
        lettre = MOTEURS_RIASEC.get(moteur)
        if lettre and lettre in codes_metier:
            criteres.append((POIDS_MOTEUR, f"Tu veux « {moteur.lower()} » : ce métier va dans ce sens"))
    if MOTEUR_SALAIRE in moteurs and rang_salaire is not None:
        criteres.append((POIDS_SALAIRE * rang_salaire,
                         f"Salaire indiqué :{metier.get('salaire', '').strip()} (HYPOTHÈSE)"))
    if MOTEUR_STABILITE in moteurs:
        marche = f"{metier.get('marcheActuel', '')} {metier.get('previsionFinEtudes', '')}"
        if any(re.search(r"\b" + re.escape(m), marche.lower()) for m in MOTS_STABILITE):
            criteres.append((POIDS_STABILITE, f"Marché : « {metier.get('marcheActuel', '').strip()} » (HYPOTHÈSE)"))

    # Durée envisagée
    limite = q_ambitions.duree_max(reponses)
    if limite and infos["duree_min"] is not None:
        filieres = ", ".join(infos["filis_duree_min"])
        if infos["duree_min"] <= limite:
            criteres.append((POIDS_DUREE, f"Des formations de {infos['duree_min']} ans y mènent ({filieres})"))
        else:
            criteres.append((-POIDS_DUREE / 2,
                             f"Les formations repérées durent au moins {infos['duree_min']} ans, "
                             f"plus que tes {limite} ans"))

    # Alternance
    veut_alternance = (valeur(reponses, "famille_travailler") in ALTERNANCE_TRAVAILLER
                       or valeur(reponses, "famille_cout") == ALTERNANCE_COUT)
    if veut_alternance and infos["apprentissage"]:
        criteres.append((POIDS_ALTERNANCE, f"{_pluriel(infos['apprentissage'], 'formation')} "
                                           "en apprentissage (Parcoursup 2025)"))

    # Département
    dep = (liste(reponses, "geo_departement") or [""])[0]
    n_dep = infos["departements"].get(normaliser_choix(dep), 0) if dep else 0
    if n_dep:
        criteres.append((POIDS_PROXIMITE, f"{_pluriel(n_dep, 'formation')} dans ton département ({dep}, "
                                          "Parcoursup 2025)"))

    # Façon d'apprendre
    style = valeur(reponses, "perso_pratique_theorie")
    for choix, filieres, mot in [(PRATIQUE, FILIERES_CONCRETES, "concrètes"),
                                 (THEORIE, FILIERES_THEORIQUES, "plus théoriques")]:
        trouvees = sorted(infos["filis"] & filieres)
        if style == choix and trouvees:
            criteres.append((POIDS_PRATIQUE, f"Accessible par des formations {mot} ({', '.join(trouvees)})"))

    # Liens de data/liens_questionnaire_metiers.csv (score calculé par metiers_du_domaine) :
    # qualités, façon de travailler, centres d'intérêt, mobilité, textes libres…
    if metier.get("score", 0) > 0 and metier.get("raisons"):
        for raison in metier["raisons"]:
            criteres.append((POIDS_LIENS * metier["score"] / len(metier["raisons"]), raison))
    elif metier.get("score", 0) < 0:  # malus (matières difficiles) : sa note est déjà dans metier["notes"]
        criteres.append((POIDS_LIENS * metier["score"], ""))

    # Métier cité
    cites = [m for m in mots_du_texte(reponses.get("ambition_metiers"), 4)
             if mot_present(m, set(re.findall(r"[a-z0-9]+", normaliser_choix(metier.get("metier", "")))))]
    if cites:
        criteres.append((POIDS_CITE, "Tu as cité ce métier dans tes ambitions"))

    # Continuité : une formation suivie (précisée au démarrage) mène à ce métier. Un seul bonus.
    cods = infos.get("cods") or set()
    for texte, codes in suivies or []:
        if cods & codes:
            criteres.append((POIDS_CONTINUITE, texte))
            break
    return criteres


def rangs_salaires(metiers: pd.DataFrame) -> dict:
    """{id_metier: rang du salaire bas entre 0 (le plus bas) et 1 (le plus haut)} parmi tous les métiers."""
    bas = metiers.set_index("id")["salaire"].map(salaire_bas).dropna()
    if bas.empty:
        return {}
    return bas.rank(pct=True, method="average").to_dict()


def classer(metiers: list[dict], reponses: dict, scores_swipe: dict, codes_domaines: dict,
            rangs: dict, infos_par_metier: dict | None = None, table_bonus: pd.DataFrame | None = None,
            suivies: list | None = None) -> list:
    """Ajoute score, pourquoi (1 ligne) et notes aux métiers (dicts de metiers_du_domaine) et les trie.

    Tri : domaine principal avant secondaire, puis score décroissant, puis nom.
    Sans aucun critère rempli : ordre alphabétique (métiers du domaine principal d'abord).
    suivies : formations suivies [(raison, {cod_aff_form})] (engine.precisions.formations_suivies).
    """
    table_bonus = q_interets.charger_bonus() if table_bonus is None else table_bonus
    bonus_interets = q_interets.bonus_domaines(reponses, table_bonus)
    resultat = []
    for m in metiers:
        infos = (infos_par_metier or {}).get(m["id_metier"]) or infos_formations(m["types_formations"])
        criteres = criteres_metier(m, infos, reponses, scores_swipe, codes_domaines, bonus_interets,
                                   rangs.get(m["id_metier"]), suivies)
        positifs = sorted((c for c in criteres if c[0] > 0), key=lambda c: -c[0])
        # La raison du quiz est presque la même pour tout le domaine : on affiche d'abord une raison
        # propre au métier (salaire, alternance, durée…), sinon celle du quiz.
        propres = [c for c in positifs if not c[1].startswith(DEBUT_RAISON_QUIZ)]
        resultat.append({
            **m,
            "score": sum(p for p, _ in criteres),
            "pourquoi": (propres or positifs)[0][1] if positifs else "",
            "raisons": [t for _, t in positifs],
            "notes": list(m.get("notes", [])) + [t for p, t in criteres if p < 0 and t],
        })
    # Métiers du domaine secondaire toujours sous ceux du domaine principal (HYPOTHÈSE de l'équipe).
    resultat.sort(key=lambda r: (bool(r.get("secondaire")), -round(r["score"], 9), normaliser_choix(r["metier"])))
    return resultat
