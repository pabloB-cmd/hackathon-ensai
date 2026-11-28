"""Formations Parcoursup proches des réponses de l'élève — propriétaire : Charles (adapté par Pablo
aux tables formations.csv + metiers.csv, voir docs/DONNEES.md).

Méthode (HYPOTHÈSE de l'équipe, pas un verdict) :
1. centres d'intérêt : chaque réponse touche des centres (table réponse -> centre, À REFAIRE :
   sans elle, cette étape est sautée) ; une formation gagne, pour chacun de ses centres, le nombre
   de réponses qui le touchent. Les centres d'une formation sont ceux des métiers qui y mènent
   (colonnes centres_interet + formations_parcoursup du fichier métiers) ;
2. métier cité (ambition_metiers) : bonus aux formations qui mènent à ce métier
   (colonne formations_parcoursup du fichier métiers) ;
3. proximité et contraintes : règles de regles_questionnaires.csv (facultatif) sur formations.csv.
   Ces règles n'excluent jamais : bonus, ou simple information / point de vigilance.
   À score égal : même département, puis même région.

Données : formations.csv (RÉEL, Parcoursup 2025, MESR, + infos carte Parcoursup 2026) ;
metiers.csv (équipe) et centres_interet.csv (Onisep). metiers.csv n'a pas encore les colonnes
centres_interet ni formations_parcoursup : les étapes 1 et 2 ne trouvent rien (Information à compléter).
"""

import re
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

from engine.colonnes import (
    A_COMPLETER,
    C_ID,
    C_LIBELLE,
    F_APPRENTISSAGE,
    F_CAPACITE,
    F_COUT,
    F_DEPARTEMENT,
    F_DISTANCE,
    F_DOMAINES,
    F_DOUBLE_CURSUS,
    F_ETABLISSEMENT,
    F_FILIERE,
    F_ID,
    F_INTERNAT,
    F_LIBELLE,
    F_LIEN,
    F_REGION,
    F_SPORT,
    F_STATUT,
    F_TAUX_ACCES,
    F_VILLE,
    FICHIER_CENTRES,
    FICHIER_FORMATIONS,
    FICHIER_METIERS,
    FICHIER_REPONSES_CENTRES,
    M_CENTRES,
    M_FORMATIONS,
    M_ID,
    M_NOM,
    R_CENTRE,
    R_CLES,
    R_REPONSE,
    SEP_CENTRES,
    SEP_LISTE,
    colonnes_ou_a_completer,
    en_liste,
)
from engine.metiers import (
    DOSSIER_DATA,
    INFO_NON_DISPONIBLE,
    _en_liste,
    _lire,
    centres_touches,
    fichiers_manquants,
    normaliser_choix,
    regles_actives,
)

# Fichiers sans lesquels le classement des formations est impossible.
FICHIERS_FORMATIONS = [FICHIER_FORMATIONS, FICHIER_METIERS, FICHIER_CENTRES]


def message_formations() -> str | None:
    """Message à afficher par la page si le classement est impossible, sinon None."""
    return INFO_NON_DISPONIBLE if fichiers_manquants(FICHIERS_FORMATIONS) else None


def message_centres() -> str | None:
    """Message si le classement par centres d'intérêt est indisponible (table à refaire), sinon None."""
    if fichiers_manquants([FICHIER_REPONSES_CENTRES]):
        return f"Lien entre tes réponses et les centres d'intérêt : {A_COMPLETER}"
    return None


BONUS_METIER_CITE = 3  # HYPOTHÈSE de l'équipe : un métier cité pèse comme 3 réponses
SANS_IDEE = {"pas encore d'idee", "je ne sais pas", "aucune idee"}
SOURCE_FORMATIONS = ("Parcoursup 2025 (MESR) ; infos établissement : MESR, carte Parcoursup 2026 ; "
                     "liens métiers et centres d'intérêt : Information à compléter")
COLONNES_FORMATIONS = [F_ID, F_LIBELLE, F_ETABLISSEMENT, F_VILLE, F_DEPARTEMENT, F_REGION, F_FILIERE,
                       F_TAUX_ACCES, F_CAPACITE, F_LIEN, F_DOMAINES, F_DOUBLE_CURSUS, F_STATUT,
                       F_APPRENTISSAGE, F_INTERNAT, F_DISTANCE, F_SPORT, F_COUT]
COLONNES_METIERS = [M_ID, M_NOM, M_CENTRES, M_FORMATIONS]
# Les règles qui citaient l'ancien fichier visent désormais formations.csv.
FICHIERS_REGLES_FORMATIONS = {FICHIER_FORMATIONS, "formations_infos.csv"}


def _vers_centres(dossier: Path) -> dict:
    """(clé de question, réponse normalisée) -> [id_centre] ; vide si la table est absente."""
    if fichiers_manquants([FICHIER_REPONSES_CENTRES], dossier):
        return {}
    table = colonnes_ou_a_completer(_lire(FICHIER_REPONSES_CENTRES, dossier), [R_CLES, R_REPONSE, R_CENTRE])
    vers = defaultdict(list)
    for cles, reponse, id_centre in table.itertuples(index=False):
        for cle in cles.split("/"):
            vers[(cle.strip(), normaliser_choix(reponse))].append(id_centre)
    return dict(vers)


@lru_cache(maxsize=None)
def charger_formations(dossier: Path = DOSSIER_DATA) -> dict:
    formations = colonnes_ou_a_completer(_lire(FICHIER_FORMATIONS, dossier), COLONNES_FORMATIONS)
    formations = formations.set_index(F_ID, drop=False)

    centres = colonnes_ou_a_completer(_lire(FICHIER_CENTRES, dossier), [C_ID, C_LIBELLE])
    id_du_libelle = dict(zip(centres[C_LIBELLE], centres[C_ID]))

    tous_metiers = colonnes_ou_a_completer(_lire(FICHIER_METIERS, dossier), COLONNES_METIERS)
    tous_metiers = tous_metiers.replace(A_COMPLETER, "")  # colonne absente = aucun lien, pas un code
    metiers = tous_metiers[[M_ID, M_NOM]].copy()
    metiers["base"] = metiers[M_NOM].map(base_metier)
    vers_parcoursup = {m: set(en_liste(s, SEP_LISTE))
                       for m, s in zip(tous_metiers[M_ID], tous_metiers[M_FORMATIONS])}

    # Centres d'une formation = centres des métiers qui y mènent ; force = nb de métiers en commun.
    compte = defaultdict(Counter)  # cod_aff_form -> {id_centre: nb de métiers}
    for id_m, libelles in zip(tous_metiers[M_ID], tous_metiers[M_CENTRES]):
        ids = [id_du_libelle[l] for l in en_liste(libelles, SEP_CENTRES) if l in id_du_libelle]
        for cod in vers_parcoursup[id_m]:
            compte[cod].update(ids)
    centres_de = {cod: list(c.items()) for cod, c in compte.items()}

    region_du_dep = (formations[formations[F_DEPARTEMENT] != ""].groupby(F_DEPARTEMENT)[F_REGION]
                     .agg(lambda s: s.mode().iat[0]).to_dict())
    return {"formations": formations, "centres_de": centres_de, "metiers": metiers,
            "metier_vers_formations": vers_parcoursup,
            "vers_centres": _vers_centres(dossier),
            "libelles": dict(zip(centres[C_ID], centres[C_LIBELLE])),
            "region_du_dep": {normaliser_choix(d): r for d, r in region_du_dep.items()}}


def base_metier(nom: str) -> str:
    """« illustrateur/trice » -> « illustrateur » ; « chef/fe comptable » -> « chef comptable »."""
    return normaliser_choix(re.sub(r"/\w+", "", nom))


def metiers_cites(texte, donnees: dict | None = None) -> list[tuple[str, str, str]]:
    """Métiers (metiers.csv) reconnus dans le texte libre : [(fragment cité, id_metier, nom du métier)]."""
    if donnees is None:
        if fichiers_manquants(FICHIERS_FORMATIONS):
            return []  # la page affiche INFO_NON_DISPONIBLE (voir message_formations)
        donnees = charger_formations()
    trouves = []
    for fragment in re.split(r"[,;\n]|\bou\b|\bet\b", normaliser_choix(" ".join(_en_liste(texte)))):
        fragment = fragment.strip(" .")
        if len(fragment) < 4 or fragment in SANS_IDEE:
            continue
        motif = re.compile(rf"(?<!\w){re.escape(fragment)}(?!\w)")
        for id_m, nom, base in donnees["metiers"].itertuples(index=False):
            # \w{0,3} : tolère une terminaison au féminin (« infirmière » pour « infirmier »)
            if motif.search(base) or re.search(rf"(?<!\w){re.escape(base)}\w{{0,3}}(?!\w)", fragment):
                trouves.append((fragment, id_m, nom))
    return trouves


def _condition_vraie(condition: str, valeur: str, departement_eleve: str) -> bool | None:
    """Évalue une condition de regles_questionnaires.csv ; None si non gérée ici."""
    cond = condition.strip()
    if cond == "égal à département de l'élève":
        return bool(departement_eleve) and normaliser_choix(valeur) == departement_eleve
    if cond.startswith("égal à "):
        return normaliser_choix(valeur) == normaliser_choix(cond[len("égal à "):])
    return None  # « distance la plus courte », « valeur élevée » : pas de donnée sur l'élève


def formations_proches(reponses, domaine: str | None = None, n: int = 10,
                       donnees: dict | None = None) -> list[dict]:
    """Les n formations Parcoursup les plus proches des réponses (st.session_state ou dict)."""
    if donnees is None:
        if fichiers_manquants(FICHIERS_FORMATIONS):
            return []  # la page affiche INFO_NON_DISPONIBLE (voir message_formations)
        donnees = charger_formations()
    formations = donnees["formations"]
    touches = (centres_touches(reponses, {"vers_centres": donnees["vers_centres"]})
               if donnees["vers_centres"] else {})

    score = defaultdict(float)
    force = defaultdict(float)
    raisons = defaultdict(list)
    libelles = donnees["libelles"]
    for cod, centres in donnees["centres_de"].items():
        for id_centre, f in centres:
            if id_centre in touches:
                score[cod] += len(touches[id_centre])
                force[cod] += f
                for r in dict.fromkeys(touches[id_centre]):
                    raisons[cod].append(f"{r} → {libelles.get(id_centre, id_centre)}")

    for fragment, id_m, nom in metiers_cites(reponses.get("ambition_metiers"), donnees):
        for cod in donnees["metier_vers_formations"].get(id_m, ()):
            score[cod] += BONUS_METIER_CITE
            raisons[cod].append(f"tu as cité « {fragment} » → mène au métier {nom}")

    candidats = [c for c in score if c in formations.index]
    if domaine:
        candidats = [c for c in candidats if domaine in formations.at[c, F_DOMAINES].split(SEP_LISTE)]
    if not candidats:
        return []

    dep_eleve = normaliser_choix((_en_liste(reponses.get("geo_departement")) or [""])[0])
    region_eleve = donnees["region_du_dep"].get(dep_eleve, "")
    notes = defaultdict(list)
    regles = regles_actives(reponses)
    regles = regles[regles["fichier"].isin(FICHIERS_REGLES_FORMATIONS)]
    sous = formations.loc[candidats]
    for r in regles.itertuples():
        colonne = F_DEPARTEMENT if r.colonne == "departement" else r.colonne
        if colonne not in sous.columns:
            continue
        for cod, valeur in sous[colonne].items():
            if not _condition_vraie(r.condition, valeur, dep_eleve):
                continue
            texte = f"tu as dit « {r.reponse} » → {r.explication_affichee}"
            if r.effet in ("bonus", "filtre souple"):
                score[cod] += float(r.poids or 0)
                raisons[cod].append(texte)
            else:  # vigilance, info : jamais de malus ni d'exclusion
                notes[cod].append(f"{'À vérifier' if r.effet == 'vigilance' else 'Info'} : {r.explication_affichee}")

    def proximite(cod):
        if dep_eleve and normaliser_choix(formations.at[cod, F_DEPARTEMENT]) == dep_eleve:
            return 0
        if region_eleve and formations.at[cod, F_REGION] == region_eleve:
            return 1
        return 2

    candidats.sort(key=lambda c: (-score[c], proximite(c), -force[c], formations.at[c, F_LIBELLE]))
    resultats = []
    for cod in candidats[:n]:
        f = formations.loc[cod]
        resultats.append({
            "cod_aff_form": cod,
            "formation": f[F_LIBELLE],
            "etablissement": f[F_ETABLISSEMENT],
            "ville": f[F_VILLE],
            "departement": f[F_DEPARTEMENT],
            "type": f[F_FILIERE],
            "taux_acces": f[F_TAUX_ACCES],
            "lien_parcoursup": f[F_LIEN],
            "statut": f[F_STATUT] or INFO_NON_DISPONIBLE,
            "apprentissage": f[F_APPRENTISSAGE] or INFO_NON_DISPONIBLE,
            "internat": f[F_INTERNAT] or INFO_NON_DISPONIBLE,
            "double_cursus": f[F_DOUBLE_CURSUS],
            "domaines": f[F_DOMAINES],
            "raisons": list(dict.fromkeys(raisons[cod])),
            "notes": list(dict.fromkeys(notes[cod])),
            "score": score[cod],
            "proximite": ["ton département", "ta région", "ailleurs"][proximite(cod)],
            "source": SOURCE_FORMATIONS,
        })
    return resultats
