"""Prépare data/formations.csv à partir de l'export Parcoursup 2025 (MESR, Licence Ouverte).

Source : https://data.enseignementsup-recherche.gouv.fr/explore/dataset/fr-esr-parcoursup
Entrées : data/raw/fr-esr-parcoursup.csv (export complet, séparateur ;)
          data/mots_cles_domaines.csv (domaine,mots_cles séparés par ;,etiquette)
Sortie  : data/formations.csv

Les colonnes `domaines` et `double_cursus` sont détectées par mots-clés dans les
libellés (HYPOTHÈSE, à vérifier sur la fiche de la formation). Les autres
colonnes sont recopiées telles quelles (RÉEL, Parcoursup 2025).

Lancer : python scripts/prepare_parcoursup.py
"""

import re
import sys
import unicodedata
from pathlib import Path

import pandas as pd

RACINE = Path(__file__).resolve().parent.parent
BRUT = RACINE / "data" / "raw" / "fr-esr-parcoursup.csv"
MOTS_CLES = RACINE / "data" / "mots_cles_domaines.csv"
SORTIE = RACINE / "data" / "formations.csv"

# Libellé de l'export (pandas suffixe ".1" le 2e doublon) -> nom de la doc officielle (§ 4)
COLONNES = {
    "Filière de formation": "LIB_FOR_VOE_INS",
    "Filière de formation.1": "form_lib_voe_acc",
    "Filière de formation détaillée bis": "fil_lib_voe_acc",
    "Filière de formation très détaillée": "detail_forma",
    "Établissement": "G_EA_LIB_VX",
    "Code UAI de l'établissement": "cod_uai",
    "Commune de l’établissement": "ville_etab",
    "Département de l’établissement": "dep_lib",
    "Région de l’établissement": "region_etab_aff",
    "Académie de l’établissement": "acad_mies",
    "Filière de formation très agrégée": "Fili",
    "Capacité de l’établissement par formation": "capa_fin",
    "Effectif total des candidats pour une formation": "voe_tot",
    "Taux d’accès": "Taux_acces_ens",
    "% d’admis néo bacheliers boursiers": "pct_bours",
    "% d’admis néo bacheliers généraux": "pct_BG",
    "% d’admis néo bacheliers technologiques": "pct_BT",
    "% d’admis néo bacheliers professionnels": "pct_BP",
}
# Colonnes ajoutées en fin de tableau
COLONNES_FIN = {
    "cod_aff_form": "cod_aff_form",
    "Lien de la formation sur la plateforme Parcoursup": "lien_parcoursup",
    "Sélectivité": "selectivite",
}
LIBELLES = ["LIB_FOR_VOE_INS", "form_lib_voe_acc", "fil_lib_voe_acc", "detail_forma"]
MOTS_DOUBLE_CURSUS = [
    "double licence", "double diplôme", "bicursus", "bi-cursus", "double cursus", "bi-licence",
]


def normaliser(texte: str) -> str:
    """Minuscules, sans accents, apostrophes unifiées."""
    texte = unicodedata.normalize("NFKD", str(texte).lower().replace("’", "'"))
    return "".join(c for c in texte if not unicodedata.combining(c))


def motif(mots: list[str]) -> re.Pattern:
    """Motif « mot entier » ; espace et tiret interchangeables."""
    parties = []
    for mot in mots:
        mot = normaliser(mot.strip())
        if mot:
            morceaux = re.split(r"[\s\-]+", mot)
            parties.append(r"[\s\-]+".join(re.escape(m) for m in morceaux))
    return re.compile(r"(?<![a-z0-9])(?:" + "|".join(parties) + r")(?![a-z0-9])")


def main() -> None:
    for chemin in (BRUT, MOTS_CLES):
        if not chemin.exists():
            sys.exit(f"Fichier introuvable : {chemin}")

    brut = pd.read_csv(BRUT, sep=";", encoding="utf-8-sig", dtype=str, keep_default_na=False)
    manquantes = [c for c in [*COLONNES, *COLONNES_FIN] if c not in brut.columns]
    if manquantes:
        sys.exit(f"Colonnes absentes de l'export : {manquantes}")

    df = brut[list(COLONNES)].rename(columns=COLONNES)
    texte = df[LIBELLES].agg(" | ".join, axis=1).map(normaliser)

    mc = pd.read_csv(MOTS_CLES, sep=",", encoding="utf-8", dtype=str, keep_default_na=False)
    if list(mc.columns) != ["domaine", "mots_cles", "etiquette"]:
        sys.exit(f"Colonnes inattendues dans {MOTS_CLES.name} : {list(mc.columns)}")
    motifs = {r.domaine: motif(r.mots_cles.split(";")) for r in mc.itertuples()}
    df["domaines"] = texte.map(lambda t: ";".join(d for d, m in motifs.items() if m.search(t)))

    m_double = motif(MOTS_DOUBLE_CURSUS)
    df["double_cursus"] = texte.map(lambda t: "oui" if m_double.search(t) else "non")

    for source, cible in COLONNES_FIN.items():
        df[cible] = brut[source]

    df.to_csv(SORTIE, index=False, encoding="utf-8")
    print(f"{len(df)} formations écrites dans {SORTIE.relative_to(RACINE)}\n")

    etiquettes = dict(zip(mc.domaine, mc.etiquette))
    print("Formations par domaine (une formation peut avoir plusieurs domaines) :")
    comptes = df["domaines"].str.split(";").explode().value_counts()
    for dom, n in comptes.items():
        print(f"  {etiquettes.get(dom, '(sans domaine)') if dom else '(sans domaine)':45} {n:6}")

    doubles = df[df["double_cursus"] == "oui"]
    print(f"\nDoubles cursus détectés : {len(doubles)}. 10 exemples :")
    for r in doubles.sample(min(10, len(doubles)), random_state=0).itertuples():
        print(f"  - {r.LIB_FOR_VOE_INS} | {r.G_EA_LIB_VX} ({r.ville_etab})")


if __name__ == "__main__":
    main()
