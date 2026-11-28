"""Recalcule la seule colonne `domaines` de data/formations.csv (14 domaines).

Mêmes règles que scripts/prepare_parcoursup.py (mots-clés de data/mots_cles_domaines.csv cherchés
dans les 4 libellés, mot entier, sans accents ; HYPOTHÈSE), sans relancer tout l'import : le fichier
brut (data/raw) n'est pas nécessaire et les colonnes ajoutées ensuite sont gardées telles quelles.

Lancer : python scripts/recalculer_domaines.py
"""

import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from prepare_parcoursup import LIBELLES, MOTS_CLES, RACINE, SORTIE, motif, normaliser  # noqa: E402


def domaines_par_formation(formations: pd.DataFrame, mots_cles: pd.DataFrame) -> pd.Series:
    """Ids de domaines séparés par « ; » pour chaque formation (vide si aucun mot-clé trouvé)."""
    texte = formations[LIBELLES].fillna("").agg(" | ".join, axis=1).map(normaliser)
    motifs = {r.domaine: motif(r.mots_cles.split(";")) for r in mots_cles.itertuples()}
    return texte.map(lambda t: ";".join(d for d, m in motifs.items() if m.search(t)))


def main() -> None:
    formations = pd.read_csv(SORTIE, dtype=str, keep_default_na=False, encoding="utf-8")
    mots_cles = pd.read_csv(MOTS_CLES, dtype=str, keep_default_na=False, encoding="utf-8")
    formations["domaines"] = domaines_par_formation(formations, mots_cles)
    formations.to_csv(SORTIE, index=False, encoding="utf-8")
    print(f"Colonne domaines recalculée pour {len(formations)} formations ({SORTIE.relative_to(RACINE)})\n")
    comptes = formations["domaines"].str.split(";").explode().value_counts()
    for dom in list(mots_cles["domaine"]) + [""]:
        print(f"  {dom or '(sans domaine)':30} {int(comptes.get(dom, 0)):6}")


if __name__ == "__main__":
    main()
