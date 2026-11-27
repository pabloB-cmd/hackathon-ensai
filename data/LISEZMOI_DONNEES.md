# Données d'orientation (France entière)

Chaque information n'est stockée qu'une fois. Les fichiers se relient par leurs identifiants.

| Fichier | Une ligne = | Clé | Source |
|---|---|---|---|
| `formations.csv` | une formation Parcoursup | `cod_aff_form` | Parcoursup 2025 (script de Charles) |
| `formations_infos.csv` | une formation Parcoursup : public/privé, apprentissage, internat, distanciel, sélection, GPS, coût Onisep si connu | `cod_aff_form` | MESR, carte Parcoursup 2026 + Onisep |
| `formations_lieux.csv` | un lieu de formation du supérieur en France (établissement, ville, GPS, statut, hébergement, coût, durée) | `id_action` ; relié à `id_formation` et à `cod_aff_form_parcoursup` | Onisep, actions de formation initiale du supérieur |
| `formations_onisep.csv` | une formation du catalogue Onisep | `id_formation` | Onisep |
| `metiers_onisep.csv` | un métier : description, quotidien, salaire, durée d'études, domaine, RIASEC officiel, conditions de travail, recrutement France | `id_metier` ; `code_rome` | Onisep + France Travail (ROME, BMO) |
| `bmo_par_metier_departement.csv` | un métier × un département : projets de recrutement 2026 | `code_rome` + `departement` | France Travail, BMO 2026 |
| `centres_interet.csv` | un centre d'intérêt Onisep | `id_centre` | Onisep |
| `liens_metier_centre.csv` | un lien métier ↔ centre d'intérêt (officiel) | `id_metier`, `id_centre` | Onisep |
| `liens_metier_formation.csv` | un lien métier ↔ formation qui y mène (officiel) | `id_metier`, `id_formation` | Onisep |
| `liens_centre_parcoursup.csv` | un lien centre d'intérêt ↔ formation Parcoursup, avec sa force | `id_centre`, `cod_aff_form_parcoursup` | calculé : centre → métiers → formations → lieux → Parcoursup |
| `reponses_vers_centres.csv` | une réponse aux questionnaires → un centre d'intérêt | `cle_question`, `reponse` | HYPOTHÈSE de l'équipe |
| `regles_questionnaires.csv` | une règle : réponse → colonne de données → bonus / info | `cle_question`, `reponse` | règles : HYPOTHÈSE ; données : officielles |
| `rome_vers_domaines.csv`, `secteurs_vers_domaines.csv` | rattachement des métiers aux 7 domaines du quiz | | HYPOTHÈSE de l'équipe |

## Chemin principal

Réponses → `reponses_vers_centres` → centres d'intérêt → `liens_metier_centre` → métiers → `liens_metier_formation` → formations Onisep → `formations_lieux` → `formations.csv` (Parcoursup) ← `formations_infos`.
`liens_centre_parcoursup.csv` est le raccourci déjà calculé de ce chemin.

## Limites

- Le rapprochement Onisep ↔ Parcoursup est automatique (même établissement, même type, libellés proches) : 7 137 formations Parcoursup sur 14 252 sont reliées à des centres d'intérêt. Les autres passent par la colonne `domaines`.
- 212 métiers Onisep n'ont pas de code ROME : pas de RIASEC officiel ni de conditions de travail.
- `metier_qui_recrute` = oui si le métier est dans le quart des métiers qui recrutent le plus en France (BMO 2026).
- Les fichiers sources bruts sont dans `data/raw/sources/` (non suivis par git).
