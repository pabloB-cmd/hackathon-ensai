# Statut — Charles

Mis à jour le 27/11/2026 (branche `feature/charles-donnees`).

## Fait
- `scripts/prepare_parcoursup.py` : lit l'export Parcoursup 2025 (`data/raw/fr-esr-parcoursup.csv`, ignoré par git), garde les 18 colonnes du § 4 (noms officiels), ajoute `domaines` et `double_cursus` (oui/non), puis `cod_aff_form`, `lien_parcoursup`, `selectivite` en fin de tableau.
- `data/formations.csv` généré : 14 252 formations (RÉEL, Parcoursup 2025, MESR).
- Détection par mots-clés (HYPOTHÈSE, à vérifier sur la fiche) : mots entiers, sans accents ni majuscules.
  - Domaines : à partir de `data/mots_cles_domaines.csv` (fichier d'Axel, non modifié).
  - Doubles cursus : 423 détectés (double licence, double diplôme, bicursus, bi-cursus, double cursus, bi-licence).

## Reste
- Tests pytest sur le script (pas encore écrits).
- Pages explorateur, formation, doubles diplômes ; `engine/formations.py`.
- Relancer le script quand les mots-clés seront complétés.

## Attendu des autres
- **Axel** : compléter `mots_cles_domaines.csv`. 3 783 formations (27 %) n'ont aucun domaine, surtout des BTS (2 635 : « BTS - Services », « BTS - Production », « BTS - Agricole »), « Autre formation » (692), CPGE (202 : « Classe préparatoire scientifique », « économique et commerciale »), « D.E secteur sanitaire ».
- **Pablo** : `data/formations.csv` est prêt à être lu (colonnes ci-dessus, UTF-8, séparateur `,`).
