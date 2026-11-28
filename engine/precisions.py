"""Précision de la formation (en cours et diplômes obtenus) — propriétaire : Charles.

Après « Ta situation actuelle » et « Tes diplômes », une 2e liste demande le type exact :
mention de licence, spécialité de BTS/BUT, filière de prépa, spécialité d'école… (« En emploi » : secteur).
- Listes RÉELLES quand Parcoursup les contient (data/formations.csv, Parcoursup 2025, MESR).
- Sinon listes de l'équipe (data/precisions_formations.csv, HYPOTHÈSE, à vérifier par Axel).
Toujours une option « Autre » qui ouvre un champ texte libre. Logique pure, sans Streamlit.

Réponse stockée dans st.session_state[CLE_DETAIL] (hors du profil, que nettoyer_profil reconstruit) :
{"en_cours": {"type": situation, "precision": …, "ecole": …, "autre": …},
 "obtenus": {diplôme: {"precision": …, "ecole": …, "autre": …}}}
"""

import unicodedata
from functools import lru_cache
from pathlib import Path

import pandas as pd

DOSSIER_DATA = Path(__file__).resolve().parent.parent / "data"
CHEMIN_FORMATIONS = DOSSIER_DATA / "formations.csv"
CHEMIN_LISTES = DOSSIER_DATA / "precisions_formations.csv"

COLONNES = ["cod_aff_form", "Fili", "form_lib_voe_acc", "fil_lib_voe_acc"]

CLE_DETAIL = "diplome_detail"
AUTRE = "Autre"
AUTRE_MAX = 60  # caractères du champ libre

# Types de précision
LISTE, TEXTE, MULTI, ECOLE = "liste", "texte", "multi", "ecole"

SOURCE_PARCOURSUP = "RÉEL · Parcoursup 2025 (MESR)"
FIL, FORM = "fil_lib_voe_acc", "form_lib_voe_acc"  # colonne du libellé choisi dans formations.csv
ETIQUETTE_EQUIPE = "HYPOTHÈSE · liste de l'équipe, à vérifier par Axel"

ECOLE_INGENIEURS, ECOLE_COMMERCE = "École d'ingénieurs", "École de commerce"
SPECIALITES_BAC_GENERAL_MAX = 2  # spécialités conservées en terminale


def _cle_tri(texte: str) -> str:
    sans_accent = unicodedata.normalize("NFKD", texte).encode("ascii", "ignore").decode()
    return sans_accent.lower()


def _uniques(valeurs) -> list:
    """Valeurs non vides, dédoublonnées sans tenir compte de la casse, triées alphabétiquement."""
    vus = {}
    for v in valeurs:
        v = str(v or "").strip()
        if v and v.lower() not in vus:
            vus[v.lower()] = v
    return sorted(vus.values(), key=_cle_tri)


# --- Données -------------------------------------------------------------------------------------

@lru_cache(maxsize=None)
def _formations(chemin=CHEMIN_FORMATIONS) -> pd.DataFrame:
    try:
        return pd.read_csv(chemin, dtype=str, keep_default_na=False, encoding="utf-8", usecols=COLONNES)
    except (OSError, ValueError):
        return pd.DataFrame(columns=COLONNES)


@lru_cache(maxsize=None)
def _listes_equipe(chemin=CHEMIN_LISTES) -> dict:
    try:
        df = pd.read_csv(chemin, dtype=str, keep_default_na=False, encoding="utf-8")
    except (OSError, ValueError):
        return {}
    listes = {}
    for nom, lib in zip(df["liste"].str.strip(), df["libelle"].str.strip()):
        if nom and lib:
            listes.setdefault(nom, []).append(lib)
    return listes


def _equipe(nom: str) -> list:
    """Liste de l'équipe, dans l'ordre du fichier (déjà triée)."""
    return list(_listes_equipe().get(nom, []))


def _filieres(fili: str) -> list:
    df = _formations()
    return _uniques(df.loc[df["Fili"] == fili, "fil_lib_voe_acc"])


def mentions_licence() -> list:
    return _filieres("Licence")


def mentions_las() -> list:
    df = _formations()
    las = df[(df["Fili"] == "Licence_Las") & df["form_lib_voe_acc"].str.startswith("Licence")]
    return _uniques(las["fil_lib_voe_acc"])


def specialites_bts() -> list:
    return _filieres("BTS")


def specialites_but() -> list:
    return _filieres("BUT")


def filieres_cpge() -> list:
    return _filieres("CPGE")


def grands_domaines() -> list:
    """Grands domaines des licences Parcoursup (« Licence - Droit-économie-gestion » → « Droit-économie-gestion »)."""
    df = _formations()
    libs = df.loc[df["Fili"] == "Licence", "form_lib_voe_acc"]
    return _uniques(l.removeprefix("Licence - ") for l in libs if "/" not in l)


def diplomes_etat() -> list:
    df = _formations()
    return _uniques(df.loc[df["fil_lib_voe_acc"].str.startswith("D.E"), "fil_lib_voe_acc"])


def autres_formations() -> list:
    """Types de « Autre formation » Parcoursup (DN MADE, DCG, BPJEPS…), hors D.E et licences pro."""
    df = _formations()
    libs = df.loc[df["Fili"] == "Autre formation", "form_lib_voe_acc"]
    return _uniques(l for l in libs if not l.startswith(("D.E", "LP ")))


# --- Précision demandée pour chaque option ------------------------------------------------------

def _spec(type_, label, options=None, source=SOURCE_PARCOURSUP, **autres) -> dict:
    return {"type": type_, "label": label, "options": list(options or []), "source": source, **autres}


def _ecole(label="Ton type d'école") -> dict:
    return _spec(ECOLE, label, [ECOLE_INGENIEURS, ECOLE_COMMERCE], ETIQUETTE_EQUIPE,
                 sous_listes={ECOLE_INGENIEURS: _equipe("ecole_ingenieurs"),
                              ECOLE_COMMERCE: _equipe("ecole_commerce")})


def precision_situation(situation: str | None) -> dict | None:
    """Précision à demander pour la situation actuelle, ou None (situation déjà précise)."""
    s = situation or ""
    if s == "CAP":
        return _spec(LISTE, "Ta spécialité de CAP", _equipe("cap"), ETIQUETTE_EQUIPE)
    if s.startswith("Seconde professionnelle"):
        return _spec(LISTE, "Ta famille de métiers", _equipe("famille_metiers"), ETIQUETTE_EQUIPE)
    if s.startswith(("Première professionnelle", "Terminale professionnelle")):
        return _spec(LISTE, "Ta spécialité de bac pro", _equipe("bac_pro"), ETIQUETTE_EQUIPE)
    if s == "BTS":
        return _spec(LISTE, "Ta spécialité de BTS", specialites_bts(), parcoursup=("BTS", FIL), court="BTS")
    if s == "BUT":
        return _spec(LISTE, "Ta spécialité de BUT", specialites_but(), parcoursup=("BUT", FIL), court="BUT")
    if s.startswith("Licence — L"):
        return _spec(LISTE, "Ta mention de licence", mentions_licence(), parcoursup=("Licence", FIL),
                     court="licence")
    if s == "Licence professionnelle":
        return _spec(LISTE, "Le domaine de ta licence pro", grands_domaines())
    if s.startswith("CPGE"):
        return _spec(LISTE, "Ta filière de prépa", filieres_cpge(), parcoursup=("CPGE", FIL), court="prépa")
    if s.startswith("PASS"):
        return _spec(TEXTE, "Ta mineure disciplinaire", source="")
    if s.startswith("L.AS"):
        return _spec(LISTE, "Ta mention de L.AS", mentions_las(), parcoursup=("Licence_Las", FIL), court="L.AS")
    if s == "École d'ingénieurs":
        return _spec(LISTE, "Ta spécialité d'école d'ingénieurs", _equipe("ecole_ingenieurs"), ETIQUETTE_EQUIPE)
    if s == "École de commerce":
        return _spec(LISTE, "Ta spécialité en école de commerce", _equipe("ecole_commerce"), ETIQUETTE_EQUIPE)
    if s == "Master":
        return _spec(LISTE, "Le domaine de ton master", grands_domaines())
    if s.startswith("Diplôme d'État"):
        return _spec(LISTE, "Ton diplôme d'État", diplomes_etat(), parcoursup=(None, FIL), court="")
    if s == "Autre formation post-bac":
        return _spec(LISTE, "Ton type de formation", autres_formations(),
                     parcoursup=("Autre formation", FORM), court="")
    if s == "Apprentissage — CAP ou bac pro":
        return _spec(LISTE, "Ta spécialité (CAP ou bac pro)",
                     _uniques(_equipe("cap") + _equipe("bac_pro")), ETIQUETTE_EQUIPE)
    if s == "En emploi":
        return _spec(LISTE, "Dans quel secteur travailles-tu ?", _equipe("secteur_emploi"), ETIQUETTE_EQUIPE)
    if s == "Apprentissage — études supérieures":
        return _spec(LISTE, "Le diplôme que tu prépares en apprentissage",
                     _equipe("diplome_apprentissage"), ETIQUETTE_EQUIPE)
    return None


def precision_diplome(diplome: str | None, specialites_bac: list | None = None) -> dict | None:
    """Précision à demander pour un diplôme obtenu, ou None (déjà précis : bac techno, brevet…)."""
    d = diplome or ""
    if d == "Bac général":
        return _spec(MULTI, "Tes spécialités de terminale (bac général)", specialites_bac or [],
                     "Liste officielle des 13 spécialités de la voie générale.",
                     max_selections=SPECIALITES_BAC_GENERAL_MAX)
    if d == "Bac professionnel":
        return _spec(LISTE, "Ta spécialité de bac pro", _equipe("bac_pro"), ETIQUETTE_EQUIPE)
    if d == "CAP":
        return _spec(LISTE, "Ta spécialité de CAP", _equipe("cap"), ETIQUETTE_EQUIPE)
    if d == "BEP":
        return _spec(LISTE, "Ta spécialité de BEP (proche des CAP et bacs pro actuels)",
                     _uniques(_equipe("cap") + _equipe("bac_pro")), ETIQUETTE_EQUIPE)
    if d == "BTS":
        return _spec(LISTE, "Ta spécialité de BTS", specialites_bts(), parcoursup=("BTS", FIL), court="BTS")
    if d == "BUT":
        return _spec(LISTE, "Ta spécialité de BUT", specialites_but(), parcoursup=("BUT", FIL), court="BUT")
    if d == "DUT":
        return _spec(LISTE, "Ta spécialité de DUT", specialites_but(),
                     "HYPOTHÈSE · intitulés des BUT actuels (Parcoursup 2025), proches des anciens DUT",
                     parcoursup=("BUT", FIL), court="DUT")
    if d == "Licence":
        return _spec(LISTE, "Ta mention de licence", mentions_licence(), parcoursup=("Licence", FIL),
                     court="licence")
    if d == "Licence professionnelle":
        return _spec(LISTE, "Le domaine de ta licence pro", grands_domaines())
    if d == "Master":
        return _spec(LISTE, "Le domaine de ton master", grands_domaines())
    if d.startswith("Diplôme d'école"):
        return _ecole("Ton école")
    return None


def precision_complete(spec: dict | None, reponse: dict | None) -> bool:
    """La précision affichée est-elle remplie ? (obligatoire dès qu'elle s'affiche)

    Liste : une option choisie ; « Autre » : champ texte non vide ; choix multiple : au moins une ;
    école : type d'école + spécialité ; texte seul : non vide.
    """
    if spec is None:
        return True
    r = reponse or {}
    autre = str(r.get("autre") or "").strip()
    if spec["type"] == TEXTE:
        return bool(autre)
    if spec["type"] == MULTI:
        return any(c in spec["options"] for c in r.get("precision") or [])
    ecole = None
    if spec["type"] == ECOLE:
        ecole = r.get("ecole")
        if ecole not in spec["options"]:
            return False
    precision = r.get("precision")
    if precision not in options_affichees(spec, ecole):
        return False
    return precision != AUTRE or bool(autre)


def options_affichees(spec: dict, ecole: str | None = None) -> list:
    """Options de la liste déroulante, « Autre » toujours en dernier."""
    if spec["type"] == ECOLE:
        options = spec["sous_listes"].get(ecole, [])
    else:
        options = spec["options"]
    return [o for o in options if o != AUTRE] + [AUTRE]


# --- Nettoyage ------------------------------------------------------------------------------------

def _texte_libre(valeur) -> str:
    return str(valeur or "").strip()[:AUTRE_MAX]


def nettoyer_reponse(spec: dict | None, reponse: dict | None) -> dict | None:
    """Ne garde qu'une réponse cohérente avec la liste proposée ; None si vide ou incohérente."""
    if spec is None or not reponse:
        return None
    autre = _texte_libre(reponse.get("autre"))
    if spec["type"] == TEXTE:
        return {"precision": None, "autre": autre} if autre else None
    if spec["type"] == MULTI:
        choix = [c for c in reponse.get("precision") or [] if c in spec["options"]]
        choix = choix[:spec.get("max_selections", len(choix))]
        return {"precision": choix} if choix else None
    ecole = None
    if spec["type"] == ECOLE:
        ecole = reponse.get("ecole")
        if ecole not in spec["options"]:
            return None
    precision = reponse.get("precision")
    if precision not in options_affichees(spec, ecole):
        precision = None
    resultat = {"precision": precision, "autre": autre if precision == AUTRE else ""}
    if ecole:
        resultat["ecole"] = ecole
    return resultat if (precision or ecole) else None


def nettoyer_detail(detail: dict | None, situation: str | None, diplomes: list | None,
                    specialites_bac: list | None = None) -> dict:
    """Détail final : précision de la situation actuelle et des diplômes cochés seulement."""
    detail = detail or {}
    en_cours = detail.get("en_cours") or {}
    propre_en_cours = {}
    if situation and en_cours.get("type") == situation:
        reponse = nettoyer_reponse(precision_situation(situation), en_cours)
        if reponse:
            propre_en_cours = {"type": situation, **reponse}
    obtenus = {}
    for diplome, reponse in (detail.get("obtenus") or {}).items():
        if diplome in (diplomes or []):
            propre = nettoyer_reponse(precision_diplome(diplome, specialites_bac), reponse)
            if propre:
                obtenus[diplome] = propre
    return {"en_cours": propre_en_cours, "obtenus": obtenus}


def resume_reponse(reponse: dict | None) -> str:
    """Texte court d'une réponse (« Informatique », « École d'ingénieurs — Mécanique », « Autre : … »)."""
    if not reponse:
        return ""
    precision = reponse.get("precision")
    if isinstance(precision, list):
        texte = ", ".join(precision)
    elif precision == AUTRE:
        texte = f"Autre : {reponse.get('autre')}" if reponse.get("autre") else "Autre"
    else:
        texte = precision or reponse.get("autre") or ""
    if reponse.get("ecole"):
        texte = f"{reponse['ecole']} — {texte}" if texte else reponse["ecole"]
    return texte


# --- Continuité : formations Parcoursup qui correspondent à la précision ----------------------------
# Utilisé par engine/score_metiers.py (critère « continuité », HYPOTHÈSE de l'équipe). Seules les listes
# lues dans Parcoursup sont reliées ; grands domaines (licence pro, master) et listes de l'équipe
# (CAP, bac pro, écoles) ne le sont pas : aucun lien inventé.

OBJECTIF_REORIENTATION = "Me réorienter"


def _codes_formation(spec: dict | None, precision) -> set:
    if not spec or not spec.get("parcoursup") or not isinstance(precision, str) or precision == AUTRE:
        return set()
    fili, colonne = spec["parcoursup"]
    df = _formations()
    masque = df[colonne] == precision
    if fili:
        masque &= df["Fili"] == fili
    return set(df.loc[masque, "cod_aff_form"])


def _intitule(spec: dict, precision: str) -> str:
    return f"{spec['court']} {precision}".strip()


def formations_suivies(detail: dict | None, objectif: str | None = None) -> list:
    """[(texte de la raison, {cod_aff_form})] pour la formation en cours et les diplômes obtenus.

    « Me réorienter » : la formation en cours n'est pas prise en compte (on ne pousse pas vers
    ce que l'élève veut quitter) ; les diplômes obtenus le restent.
    """
    detail = detail or {}
    suivies = []
    en_cours = detail.get("en_cours") or {}
    if en_cours.get("type") and objectif != OBJECTIF_REORIENTATION:
        spec = precision_situation(en_cours["type"])
        codes = _codes_formation(spec, en_cours.get("precision"))
        if codes:
            suivies.append((f"Dans la continuité de ta formation actuelle ({_intitule(spec, en_cours['precision'])})",
                            codes))
    for diplome, reponse in (detail.get("obtenus") or {}).items():
        spec = precision_diplome(diplome)
        codes = _codes_formation(spec, (reponse or {}).get("precision"))
        if codes:
            suivies.append((f"Dans la continuité de ton diplôme ({_intitule(spec, reponse['precision'])})", codes))
    return suivies
