"""Ajoute à data/metiers.csv les colonnes visées par data/liens_questionnaire_metiers.csv.

HYPOTHÈSE de l'équipe : chaque valeur est DÉDUITE automatiquement du domaine du métier (codes RIASEC
de data/domaines.csv), de mots de son nom ou de sa description, et, pour l'apprentissage et la durée,
des formations Parcoursup 2025 reliées à ses types (data/types_formations.csv). Rien n'est vérifié à la main.

Relançable : seules les colonnes de COLONNES_DEDUITES sont réécrites, les autres sont gardées telles quelles.
Lancer : python scripts/enrichir_metiers.py
"""

import re
import sys
from pathlib import Path

import pandas as pd

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE))

from engine.metiers import charger_donnees, normaliser_choix, preparer_donnees, _scores_metiers  # noqa: E402
from engine.score_metiers import MOTS_STABILITE, infos_formations, salaire_bas  # noqa: E402

DATA = RACINE / "data"
ETIQUETTE = ("HYPOTHÈSE : colonnes déduites du domaine (RIASEC), du nom et de la description "
             "par scripts/enrichir_metiers.py ; apprentissage et durée : Parcoursup 2025")
SALAIRE_CADRE = 35000  # €/an brut, bas de fourchette (HYPOTHÈSE)

# Centres d'intérêt : libellés de liens_questionnaire_metiers.csv (vérifiés plus bas).
CENTRES_LETTRE = {  # lettre RIASEC dominante du domaine
    "I": ["j'aime faire des découvertes"],
    "C": ["j'aime organiser, planifier", "j'ai le souci du détail"],
    "S": ["je souhaite prendre soin des autres", "j'ai le sens du contact"],
    "E": ["j'ai le sens des affaires", "j'aime communiquer, convaincre"],
    "A": ["je suis un / une artiste"],
    "R": ["j'aime le travail manuel"],
}
CENTRES_DOMAINE = {
    "donnees_chiffres": ["j'aime manier les chiffres", "j'aime les nouvelles technologies",
                         "j'ai le souci du détail"],
    "sante": ["je souhaite prendre soin des autres", "j'aime faire des découvertes"],
    "droit_politique": ["j'aime jouer avec les mots", "j'ai le sens du service public"],
    "commerce_gestion": ["j'ai le sens des affaires", "j'aime manier les chiffres", "j'ai le souci du détail"],
    "ingenierie_industrie": ["j'aime les nouvelles technologies", "j'ai envie de créer, construire, rénover"],
    "social_education": ["je souhaite enseigner, transmettre", "j'ai le sens du contact"],
    "arts_design_communication": ["je suis un / une artiste", "j'aime communiquer, convaincre"],
    "nature_ressources": ["j'aime la nature", "je souhaite protéger la planète"],
    "accueil_tourisme": ["j'aime me déplacer, voyager", "je m'intéresse à d'autres cultures"],
    "batiment_industrie": ["j'ai envie de créer, construire, rénover", "j'aime le travail manuel"],
    "artisanat_metiers_manuels": ["j'aime le travail manuel", "j'ai envie de créer, construire, rénover"],
    "transport_logistique": ["j'aime me déplacer, voyager", "j'aime organiser, planifier",
                             "j'ai le souci du détail"],
    "commerce_services": ["j'ai le sens du contact", "j'ai le sens des affaires"],
    "restauration": ["j'aime cuisiner", "j'aime le travail manuel"],
}
CENTRES_MOTS = {  # regex sur le nom normalisé (sans accents, minuscules)
    r"animal|animaux|veterin|soigneur|eleveur|equin|canin|toilett": ["j'aime m'occuper d'animaux"],
    r"sport|coach|fitness|moniteur|educateur sportif": ["j'aime le sport, l'activité physique"],
    r"pompier|secour|police|gendarm|militaire|ambulanc|urgen|sauvet": [
        "je souhaite protéger et secourir", "j'aime les sensations fortes"],
    r"pilote|cascad|plongeur|guide de haute|alpin": ["j'aime les sensations fortes"],
    r"dessin|illustr|graphi|peintre|animat|bande dessinee|storyboard": ["j'aime dessiner"],
    r"journalis|redact|ecrivain|tradu|interprete|correct|copywriter|editeur|communication": [
        "j'aime jouer avec les mots"],
    r"regisseur|spectacle|son|lumiere|machiniste|costum|decor|scene": [
        "j'ai envie de travailler dans les coulisses du spectacle"],
    r"enseign|professeur|formateur|educateur|instituteur": ["je souhaite enseigner, transmettre"],
    r"directeur|responsable|chef |manager|dirigeant|fondateur|gerant": ["j'aime diriger"],
    r"donnee|data|informati|developpeur|cyber|logiciel|numerique|reseau|cloud|intelligence artificielle": [
        "j'aime les nouvelles technologies"],
    r"environnement|ecolog|energie|climat|biodiversit|recycl|eau|forest|agricult|paysag": [
        "je souhaite protéger la planète"],
    r"public|territorial|fonction publique|administration": ["j'ai le sens du service public"],
    r"cuisin|patissier|boulanger|chef de partie|commis|traiteur": ["j'aime cuisiner"],
    r"compta|audit|actuaire|statisti|financ|controleur de gestion": ["j'aime manier les chiffres"],
    r"compta|controleur|qualite|audit|conformit|juriste|notaire|greffier": ["j'ai le souci du détail"],
    r"tourisme|international|export|steward|hotesse": [
        "j'aime me déplacer, voyager", "je m'intéresse à d'autres cultures"],
}

MOTS = {  # colonne oui/non -> regex sur le nom normalisé
    "contact_public": r"vend|conseill|accueil|infirm|medecin|pharmac|commerc|serveur|receptio|guide|"
                      r"enseign|professeur|educat|animat|agent|hote|steward|coiff|esthetic|caissier",
    "travail_physique": r"ouvrier|macon|carrel|plomb|electricien|menuis|charpent|couvreur|peintre|"
                        r"cuisin|boulang|patiss|jardin|paysag|agricult|livreur|chauffeur|cariste|"
                        r"manutention|demenag|pompier|soudeur|mecanicien",
    "en_exterieur": r"jardin|paysag|agricult|forest|guide|chantier|travaux|couvreur|livreur|chauffeur|"
                    r"pilote|marin|pecheur|geometre|bucheron|viticult|maraich",
    "travail_projet_equipe": r"chef de projet|projet|manager|ingenieur|product|scrum|equipe|evenement",
    "travail_autonome_isole": r"statistic|tradu|developpeur|ecrivain|redact|chercheur|analyste|"
                              r"actuaire|artisan|illustr|data scientist",
    "international": r"international|export|import|pilote|steward|hotesse|tradu|interprete|diplomat|"
                     r"douan|fret|maritime|tourisme",
    "secteur_public": r"enseign|professeur|police|gendarm|magistrat|juge|greffier|territorial|"
                      r"fonction publique|pompier|militaire|inspecteur|attache d.administration|diplomat",
}
VERT = (r"environnement|ecolog|energie|renouvelable|climat|biodiversit|recycl|dechet|durable|"
        r"eolien|solaire|pompe a chaleur|isolation|bio\b|agroecolog|transition")

COLONNES_DEDUITES = ["riasec_rome", "centres_interet", "contact_public", "travail_physique", "en_exterieur",
                     "travail_projet_equipe", "travail_autonome_isole", "international", "secteur_public",
                     "emploi_cadre", "transition_ecologique", "alternance_possible", "metier_qui_recrute",
                     "ambition_duree", "etiquette_colonnes_deduites"]


def _oui(condition: bool) -> str:
    return "oui" if condition else "non"


def _duree(annees) -> str:
    if annees is None:
        return ""
    if annees <= 2:
        return "2 ans"
    if annees <= 3:
        return "3 ans"
    if annees <= 5:
        return "5 ans"
    return "Plus"


def enrichir(metiers: pd.DataFrame, domaines: pd.DataFrame, libelles_centres: dict) -> pd.DataFrame:
    codes = dict(zip(domaines["id"], domaines["codes_riasec"]))
    df = metiers.drop(columns=[c for c in COLONNES_DEDUITES if c in metiers.columns]).copy()
    lignes = []
    for _, m in df.iterrows():
        code = codes.get(m["domainId"], "")
        dominante = code[:1]
        nom = normaliser_choix(m["nom"])
        texte = normaliser_choix(f"{m['nom']} {m['description']}")
        centres = list(CENTRES_LETTRE.get(dominante, [])) + CENTRES_DOMAINE.get(m["domainId"], [])
        for motif, cs in CENTRES_MOTS.items():
            if re.search(motif, nom):
                centres += cs
        centres = [libelles_centres[normaliser_choix(c)] for c in dict.fromkeys(centres)]
        types = [t.strip() for t in str(m["formationIds"]).split("|") if t.strip()]
        infos = infos_formations(types)
        marche = normaliser_choix(f"{m['marcheActuel']} {m['previsionFinEtudes']}")
        salaire = salaire_bas(m["salaire"])
        lignes.append({
            "riasec_rome": ";".join(code),  # « I;C » : la condition « contient X » découpe sur « ; »
            "centres_interet": "|".join(centres),
            "contact_public": _oui(dominante in "SE" or bool(re.search(MOTS["contact_public"], nom))),
            "travail_physique": _oui(dominante == "R" or bool(re.search(MOTS["travail_physique"], nom))),
            "en_exterieur": _oui(m["domainId"] in {"nature_ressources", "batiment_industrie", "transport_logistique"}
                                 or bool(re.search(MOTS["en_exterieur"], nom))),
            "travail_projet_equipe": _oui(dominante in "ES"
                                          or bool(re.search(MOTS["travail_projet_equipe"], nom))),
            "travail_autonome_isole": _oui((dominante in "IC" and "S" not in code)
                                           or bool(re.search(MOTS["travail_autonome_isole"], nom))),
            "international": _oui(m["domainId"] == "accueil_tourisme"
                                  or bool(re.search(MOTS["international"], nom))),
            "secteur_public": _oui(bool(re.search(MOTS["secteur_public"], nom))),
            "emploi_cadre": _oui(salaire is not None and salaire >= SALAIRE_CADRE),
            "transition_ecologique": "Emploi Vert" if re.search(VERT, texte) else "",
            "alternance_possible": _oui(infos["apprentissage"] > 0),
            "metier_qui_recrute": _oui(any(re.search(r"\b" + re.escape(normaliser_choix(w)), marche)
                                           for w in MOTS_STABILITE)),
            "ambition_duree": _duree(infos["duree_min"]),
            "etiquette_colonnes_deduites": ETIQUETTE,
        })
    return pd.concat([df.reset_index(drop=True), pd.DataFrame(lignes)], axis=1)


def liens_sans_metier(liens: pd.DataFrame, metiers: pd.DataFrame) -> list:
    """Liens de poids > 0 (hors texte libre et durée) qui ne touchent aucun métier."""
    donnees = preparer_donnees(liens, metiers)
    morts = []
    for ligne in donnees["liens"].itertuples():
        if ligne.poids <= 0 or ligne.cible == "ambition_duree" or "(texte libre)" in ligne.reponse:
            continue
        score, _, _ = _scores_metiers({ligne.cle_question: [ligne.reponse]},
                                      {**donnees, "liens": donnees["liens"].loc[[ligne.Index]]})
        if not score:
            morts.append(f"{ligne.cle_question} = {ligne.reponse} -> {ligne.cible}")
    return morts


def main():
    lire = dict(dtype=str, keep_default_na=False, encoding="utf-8")
    metiers = pd.read_csv(DATA / "metiers.csv", **lire)
    domaines = pd.read_csv(DATA / "domaines.csv", **lire)
    liens = pd.read_csv(DATA / "liens_questionnaire_metiers.csv", **lire)
    libelles = {normaliser_choix(c): c for c in liens.loc[liens["type_lien"] == "centre_interet", "cible"]}
    resultat = enrichir(metiers, domaines, libelles)
    morts = liens_sans_metier(liens, resultat)
    for col in [c for c in COLONNES_DEDUITES[2:-2] if c != "transition_ecologique"]:
        print(f"{col:24} oui : {(resultat[col] == 'oui').sum()}")
    print(f"{'transition_ecologique':24} Emploi Vert : {(resultat['transition_ecologique'] != '').sum()}")
    print("ambition_duree :", resultat["ambition_duree"].replace("", "(vide)").value_counts().to_dict())
    if morts:
        print("Liens qui ne touchent aucun métier :", *morts, sep="\n  ")
        sys.exit(1)
    resultat.to_csv(DATA / "metiers.csv", index=False, encoding="utf-8")
    charger_donnees.cache_clear()
    print(f"OK : {len(resultat)} métiers, {len(COLONNES_DEDUITES)} colonnes déduites écrites dans data/metiers.csv")


if __name__ == "__main__":
    main()
