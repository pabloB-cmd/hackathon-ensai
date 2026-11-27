# Données d'orientation (France entière)

Chaque information n'est stockée qu'une fois. Les fichiers se relient par leurs identifiants.

| Fichier | Une ligne = | Clé | Source |
|---|---|---|---|
| `formations.csv` | une formation Parcoursup, avec en plus : public/privé, coût, apprentissage, internat, distanciel, sélection, GPS | `cod_aff_form` | Parcoursup 2025 (script de Charles) + carte Parcoursup 2026 + Onisep |
| `metiers_onisep.csv` | un métier : description, quotidien, salaire, durée d'études, domaine, RIASEC officiel, conditions de travail, recrutement France, **et les formations qui y mènent** (`diplomes_vises`, `parcours_apres_bac`, `filieres_parcoursup`, `exemples_formations`, `formations_parcoursup` = liste des `cod_aff_form` séparés par `;`, `nb_formations_parcoursup`) | `id_metier` ; `code_rome` | Onisep + France Travail (ROME, BMO) |
| `centres_interet.csv` | un centre d'intérêt Onisep | `id_centre` | Onisep |

## Page métier : formations qui mènent au métier

1. Afficher `parcours_apres_bac` (les grandes voies après le bac).
2. Lister les formations Parcoursup précises : `formations_parcoursup` (identifiants `cod_aff_form` de `formations.csv`, 490 métiers en ont).
3. Sinon, ou en complément : filtrer `formations.csv` sur `Fili` ∈ `filieres_parcoursup` et `domaines` contient `domaine_principal`.

## Limites

- Le lien métier → formation Parcoursup est automatique (Onisep → même établissement, même type, libellés proches) : à vérifier.
- 212 métiers Onisep n'ont pas de code ROME : pas de RIASEC officiel ni de conditions de travail.
- Les liens questionnaire → métiers/formations sont à refaire.
- Les fichiers sources bruts sont dans `data/raw/sources/` (non suivis par git).
