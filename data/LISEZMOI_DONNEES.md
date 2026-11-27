# Données d'orientation (France entière)

Chaque information n'est stockée qu'une fois. Les fichiers se relient par leurs identifiants.

| Fichier | Une ligne = | Clé | Source |
|---|---|---|---|
| `formations.csv` | une formation Parcoursup, avec en plus : public/privé, coût, apprentissage, internat, distanciel, sélection, GPS | `cod_aff_form` | Parcoursup 2025 (script de Charles) + carte Parcoursup 2026 + Onisep |
| `metiers_onisep.csv` | un métier : description, quotidien, salaire, durée d'études, domaine, RIASEC officiel, conditions de travail, recrutement France, **et les formations qui y mènent** (`diplomes_vises`, `parcours_apres_bac`, `filieres_parcoursup`, `exemples_formations`, `formations_parcoursup` = liste des `cod_aff_form` séparés par `;`, `nb_formations_parcoursup`) | `id_metier` ; `code_rome` | Onisep + France Travail (ROME, BMO) |

| `liens_questionnaire_metiers.csv` | une réponse aux questionnaires → un critère métier : un centre d'intérêt (cherché dans `centres_interet` de `metiers_onisep.csv`) ou une colonne (`riasec_rome`, `contact_public`…), avec un poids | `cle_question`, `reponse` | HYPOTHÈSE de l'équipe |
| `liens_questionnaire_formations.csv` | une réponse aux questionnaires → une colonne de `formations.csv` (Fili, statut, apprentissage, internat, dep_lib…), avec un effet (bonus, filtre, vigilance, info) | `cle_question`, `reponse` | HYPOTHÈSE de l'équipe |

## Questionnaire → métiers → formations

1. Pour chaque réponse, lire les lignes de `liens_questionnaire_metiers.csv` (`reponse` = texte exact du choix dans engine/questionnaires/).
2. Score d'un métier = somme des `poids` des lignes vérifiées (`type_lien` = centre_interet : `cible` est contenu dans `centres_interet` ; colonne_metier : appliquer `condition` à la colonne `cible`).
3. Formations : bonus si la formation est dans `formations_parcoursup` d'un métier bien classé, ou dans son `domaine_principal` ; puis appliquer `liens_questionnaire_formations.csv`.
4. Les réponses Famille ne font jamais disparaître une formation : seulement bonus, info ou vigilance.

## Page métier : formations qui mènent au métier

1. Afficher `parcours_apres_bac` (les grandes voies après le bac).
2. Lister les formations Parcoursup précises : `formations_parcoursup` (identifiants `cod_aff_form` de `formations.csv`, 490 métiers en ont).
3. Sinon, ou en complément : filtrer `formations.csv` sur `Fili` ∈ `filieres_parcoursup` et `domaines` contient `domaine_principal`.

## Limites

- Le lien métier → formation Parcoursup est automatique (Onisep → même établissement, même type, libellés proches) : à vérifier.
- 212 métiers Onisep n'ont pas de code ROME : pas de RIASEC officiel ni de conditions de travail.
- Les liens questionnaire → métiers/formations sont à refaire.
- Les fichiers sources bruts sont dans `data/raw/sources/` (non suivis par git).
