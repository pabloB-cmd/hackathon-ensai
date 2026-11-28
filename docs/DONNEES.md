# Données de l'appli (data/)

Tout est en CSV dans `data/` : aucune API pendant la démo. Chaque information n'est stockée qu'une fois ; les fichiers se relient par leurs identifiants.
Les noms de fichiers et de colonnes utilisés par le code sont dans `engine/colonnes.py`. Une colonne attendue absente s'affiche « Information à compléter ».
Les fichiers sources bruts sont dans `data/raw/` (non suivi par git).

Étiquettes : **RÉEL** (source + date), **SIMULÉ**, **HYPOTHÈSE** (choix de l'équipe).

## Comment les tables se relient

```
domaines.id ◄── metiers.domainId                 (domaine principal, 14 domaines)
domaines.id ◄── metiers.secondaryDomainIds       (domaine secondaire, vide pour 58 métiers)
domaines.id ◄── formations.domaines              (liste « ; » ; 14 domaines ; vide pour 2 935 formations)
domaines.id ◄── cartes.domaine_exemple           (≥ 4 cartes par domaine)
metiers.formationIds ──► types_formations.type_id ──► formations (Fili + filière exacte + mots-clés du libellé, HYPOTHÈSE)
formations.cod_uai = établissement (plusieurs formations par établissement ; pas de table à part)
```

Page métier : types de formation (`formationIds`) + formations Parcoursup reliées par `types_formations.csv`. Types sans équivalent Parcoursup (CAP, bac pro…) : « information non disponible ».

---

## formations.csv
- **Rôle** : une ligne = une formation Parcoursup dans un établissement (14 252 lignes). Explorateur, fiches formation, doubles cursus, formations proches.
- **Clé** : `cod_aff_form` (unique). Établissement : `cod_uai` (4 058 établissements).
- **Colonnes** : `LIB_FOR_VOE_INS`, `form_lib_voe_acc`, `fil_lib_voe_acc`, `detail_forma`, `G_EA_LIB_VX` (établissement), `cod_uai`, `ville_etab`, `dep_lib`, `region_etab_aff`, `acad_mies`, `Fili`, `capa_fin`, `voe_tot`, `Taux_acces_ens`, `pct_bours`, `pct_BG`, `pct_BT`, `pct_BP`, `domaines`, `double_cursus`, `cod_aff_form`, `lien_parcoursup`, `selectivite`, `statut_etablissement`, `cout_indicatif`, `cout_scolarite_onisep`, `apprentissage`, `internat`, `partiellement_a_distance`, `amenagement_sportif`, `epreuves_selection`, `latitude`, `longitude`.
- **Source** : Parcoursup 2025 (MESR, Licence Ouverte), via `scripts/prepare_parcoursup.py` ; infos établissement : carte Parcoursup 2026 ; `cout_scolarite_onisep` : Onisep.
- **Étiquette** : RÉEL (Parcoursup 2025). Sauf `domaines` : HYPOTHÈSE (mots-clés de `mots_cles_domaines.csv`, recalculés par `scripts/recalculer_domaines.py` sans toucher aux autres colonnes). `cout_indicatif` : catégorie déduite du statut (« à vérifier » pour le privé).
- **Maintenu par** : Charles.

## metiers.csv
- **Rôle** : une ligne = un métier (370 lignes, ids et noms uniques). Métiers d'un domaine, fiche métier, métier cité dans le texte libre.
- **Clé** : `id` (unique).
- **Colonnes** : `id`, `domainId`, `domainNom`, `secondaryDomainIds`, `nom`, `formationIds` (types « | »), `salaire` (texte, brut/an), `description`, `marcheActuel`, `previsionFinEtudes`, plus les colonnes déduites par `scripts/enrichir_metiers.py` (HYPOTHÈSE, colonne `etiquette_colonnes_deduites`) : `riasec_rome`, `centres_interet`, `contact_public`, `travail_physique`, `en_exterieur`, `travail_projet_equipe`, `travail_autonome_isole`, `international`, `secteur_public`, `emploi_cadre`, `transition_ecologique`, `alternance_possible`, `metier_qui_recrute`, `ambition_duree`.
- **Absentes** : quotidien, lien Onisep, source, chiffres France Travail BMO 2026, codes Parcoursup → affichés « Information à compléter ».
- **Source** : Information à compléter (aucune source indiquée dans le fichier).
- **Étiquette** : HYPOTHÈSE (fichier de l'équipe) tant que la source n'est pas donnée.
- **Maintenu par** : Axel.

## liens_questionnaire_metiers.csv
- **Rôle** : une réponse au quiz de départ (questions 6 à 15) → un critère métier, avec un poids (`engine/metiers.py`). Poids négatif (`matieres_difficiles`) : le métier descend et une note « À vérifier » s'affiche.
- **Colonnes** : `cle_question`, `reponse`, `type_lien`, `cible`, `condition`, `poids`, `explication_affichee`, `statut`.
- **Source** : équipe (méthode de Charles, docs/PROMPT_5_QCM.md ; lignes `matieres_difficiles`, `qualite_vie`, `ambition_court_terme`, `ambition_long_terme` ajoutées par Pablo le 28/11/2026).
- **Étiquette** : HYPOTHÈSE.
- **État** : chaque lien touche au moins un métier (tests/test_liens_qcm.py). Les lignes des anciens questionnaires (loisirs, qualités, motivations…) restent mais ne sont plus déclenchées : leurs questions ne sont plus posées.
- **Maintenu par** : Charles.

## liens_questionnaire_formations.csv
- **Rôle** : une réponse → une colonne de `formations.csv` (Fili, statut, apprentissage, internat, dep_lib…), avec un effet (bonus, filtre souple, vigilance, info). Tri des établissements.
- **Colonnes** : `cle_question`, `reponse`, `colonne`, `condition`, `effet`, `poids`, `explication_affichee`, `statut`.
- **Source** : équipe (lignes `ambition_court_terme`, `geo_rester_parents`, `geo_autre_region`, `geo_temps_trajet_max` « Jusqu'à 1 h » ajoutées par Pablo le 28/11/2026). **Étiquette** : HYPOTHÈSE. Toujours valable (ne dépend pas du fichier métiers).
- **Maintenu par** : Charles.

## types_formations.csv
- **Rôle** : relie un type de `metiers.formationIds` (ex. `but_sd`) aux formations de `formations.csv` (`engine/types_formations.py`). Sert à la fiche métier (établissements) et au score des métiers (`engine/score_metiers.py` : durée, apprentissage, département).
- **Colonnes** : `type_id`, `Fili` (« ; » si plusieurs ; vide = toutes), `filiere_exacte` (valeurs de `fil_lib_voe_acc`, « ; »), `mots_cles` (« ; », mot entier sans accents), `avec_etablissement` (oui = mots-clés cherchés aussi dans le nom de l'établissement), `etiquette`. Toutes les conditions remplies doivent être vraies ; tout vide = aucune formation.
- **État** : 95 types ; 77 reliés ; 18 sans formation (CAP / bac pro hors Parcoursup, `bts_design_graphique`, `ecole_actuariat_statistique`).
- **Source** : équipe. **Étiquette** : HYPOTHÈSE (les formations trouvées, elles, sont RÉELLES).
- **Maintenu par** : Pablo.

## durees_filieres.csv
- **Rôle** : durée habituelle d'une filière Parcoursup (écran Formation).
- **Colonnes** : `Fili`, `duree`, `etiquette`.
- **Source** : équipe. **Étiquette** : HYPOTHÈSE (à vérifier par Axel).
- **Maintenu par** : Pablo.

## centres_interet.csv
- **Rôle** : les 30 centres d'intérêt Onisep (« j'ai le sens du contact »), reliés aux métiers par leur libellé. Plus utilisé tant que `metiers.csv` n'a pas de colonne centres d'intérêt.
- **Colonnes** : `id_centre`, `centre_interet`, `riasec`, `statut_riasec`, `source`.
- **Source** : Onisep, tables de référence Idéo, octobre 2026.
- **Étiquette** : RÉEL (libellés) ; `riasec` : HYPOTHÈSE (équipe).
- **Maintenu par** : Charles (à confirmer).

## domaines.csv
- **Rôle** : les 14 domaines (accueil, résultats du quiz, métiers d'un domaine).
- **Colonnes** : `id`, `nom`, `codes_riasec`, `emoji`, `description`, `metiers` (exemples « ; »). Plus de `source_url`, `date_info`, `etiquette` → « Information à compléter ».
- **Source** : équipe. `batiment_industrie` et `artisanat_metiers_manuels` ajoutés le 28/11/2026 (à la place de `batiment_btp` et `industrie_fabrication`) pour correspondre à `metiers.csv`.
- **Étiquette** : HYPOTHÈSE.
- **Maintenu par** : Axel.

## cartes.csv
- **Rôle** : les 100 cartes du quiz à swiper (16–17 par type RIASEC, ≥ 4 par domaine ; `domaine_exemple` donne aussi un petit bonus au domaine, `engine/profil.bonus_cartes`).
- **Colonnes** : `id`, `texte`, `type_riasec`, `domaine_exemple`.
- **Source** : équipe.
- **Étiquette** : HYPOTHÈSE (pas de colonne d'étiquette dans le fichier).
- **Maintenu par** : Axel.

## mots_cles_domaines.csv
- **Rôle** : mots-clés qui rattachent une formation à un domaine (colonne `domaines` de formations.csv) et au profil.
- **Colonnes** : `domaine`, `mots_cles`, `etiquette` (contient en fait le nom du domaine).
- **Source** : équipe.
- **Étiquette** : HYPOTHÈSE.
- **Maintenu par** : Information à compléter.

## bonus_profil.csv
- **Rôle** : petit bonus aux domaines selon les matières aimées (quiz de départ). Les lignes loisirs / activités ne sont plus déclenchées.
- **Colonnes** : `reponse`, `domaine`, `bonus`, `etiquette`.
- **Source** : équipe.
- **Étiquette** : HYPOTHÈSE.
- **Maintenu par** : Pablo (à confirmer).

## dispositifs.csv
- **Rôle** : aides et dispositifs (bourses…) proposés selon les réponses (page opportunités).
- **Colonnes** : `nom`, `type`, `pour_qui`, `description_courte`, `lien_officiel`, `date_verification`, `condition_declenchement`, `etiquette`.
- **Source** : Information à compléter (`lien_officiel` et `date_verification` vides).
- **Étiquette** : HYPOTHÈSE.
- **Maintenu par** : Information à compléter.

## referentiel_situations.csv
- **Rôle** : liste fermée des situations actuelles (6e … études sup) pour l'écran de démarrage.
- **Colonnes** : `categorie`, `libelle`, `etiquette`, `source`.
- **Source** : nomenclatures officielles du ministère (Éducation nationale / Enseignement supérieur).
- **Étiquette** : RÉEL (à vérifier par Axel).
- **Maintenu par** : Pablo (à confirmer).

## referentiel_diplomes.csv
- **Rôle** : liste fermée des diplômes obtenus pour l'écran de démarrage.
- **Colonnes** : `categorie`, `libelle`, `etiquette`, `source`.
- **Source** : nomenclatures officielles du ministère, à vérifier par Axel.
- **Étiquette** : RÉEL (à vérifier par Axel).
- **Maintenu par** : Pablo (à confirmer).

---

## Manque / à refaire
- **Source de `metiers.csv`** (Axel) : sans elle, tout le fichier reste HYPOTHÈSE.
- **Questions posées** (quiz de départ, bloc Lieu) et leurs effets : `engine/effets_qcm.py`.
- `reponses_vers_centres.csv` et `regles_questionnaires.csv` : absents ; facultatifs, les étapes correspondantes sont sautées.
- 2 935 formations sans domaine.
- Cartes réécrites / réaffectées et mots-clés des 7 nouveaux domaines : à relire par Axel.
