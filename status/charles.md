# Statut — Charles

Mis à jour le 27/11/2026 (branche `feature/charles-donnees`, origin/main fusionné).

## Fait
- `scripts/prepare_parcoursup.py` : lit l'export Parcoursup 2025 (`data/raw/fr-esr-parcoursup.csv`, ignoré par git), garde les 18 colonnes du § 4 (noms officiels), ajoute `domaines` et `double_cursus` (oui/non), puis `cod_aff_form`, `lien_parcoursup`, `selectivite` en fin de tableau.
- `data/formations.csv` régénéré avec le `mots_cles_domaines.csv` de main (7 domaines) : 14 252 formations (RÉEL, Parcoursup 2025, MESR).
- Détection par mots-clés (HYPOTHÈSE, à vérifier sur la fiche) : mots entiers, sans accents ni majuscules.
  - Domaines : à partir de `data/mots_cles_domaines.csv` (version de main, non modifiée).
  - Doubles cursus : 423 détectés (double licence, double diplôme, bicursus, bi-cursus, double cursus, bi-licence).
- Merge de origin/main : pytest OK (34 tests).

## Reste
- Tests pytest sur le script (pas encore écrits).
- Pages explorateur, formation, doubles diplômes ; `engine/formations.py`.
- Relancer le script quand les mots-clés seront complétés.

## Attendu des autres
- **Axel** : la version de `mots_cles_domaines.csv` sur main n'a que 7 domaines (« Langues », « Histoire, Géographie & Philosophie », « Tourisme, Hôtellerie & Restauration » ont disparu) : est-ce voulu ? 4 347 formations (30 %) n'ont aucun domaine : BTS (2 771), « Autre formation » (800), Licence (365), CPGE (202).
- **Pablo** : `data/formations.csv` est prêt à être lu (colonnes ci-dessus, UTF-8, séparateur `,`).
