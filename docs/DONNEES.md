# Données de l'appli (data/)

Tout est en CSV dans `data/` : aucune API pendant la démo. Chaque information n'est stockée qu'une fois ; les fichiers se relient par leurs identifiants.
Les noms de fichiers et de colonnes utilisés par le code sont dans `engine/colonnes.py`. Une colonne attendue absente s'affiche « Information à compléter ».
Les fichiers sources bruts sont dans `data/raw/` (non suivi par git).

Étiquettes : **RÉEL** (source + date), **SIMULÉ**, **HYPOTHÈSE** (choix de l'équipe).

## Comment les tables se relient

```
domaines.id ◄── metiers_onisep.domaine_principal
domaines.id ◄── formations.domaines              (liste « ; » ; vide pour 4 347 formations)
metiers_onisep.formations_parcoursup ──► formations.cod_aff_form   (liste « ; » ; 490 métiers reliés)
metiers_onisep.filieres_parcoursup   ──► formations.Fili           (liste « ; », lien plus large)
metiers_onisep.centres_interet       ──► centres_interet.centre_interet (libellés « | »)
formations.cod_uai = établissement (plusieurs formations par établissement ; pas de table à part)
```

Page métier, formations qui y mènent : 1) `parcours_apres_bac` ; 2) `formations_parcoursup` ; 3) sinon, filtrer `formations.csv` sur `Fili` ∈ `filieres_parcoursup` et `domaines` contient `domaine_principal`.

---

## formations.csv
- **Rôle** : une ligne = une formation Parcoursup dans un établissement (14 252 lignes). Explorateur, fiches formation, doubles cursus, formations proches.
- **Clé** : `cod_aff_form` (unique). Établissement : `cod_uai` (4 058 établissements).
- **Colonnes** : `LIB_FOR_VOE_INS`, `form_lib_voe_acc`, `fil_lib_voe_acc`, `detail_forma`, `G_EA_LIB_VX` (établissement), `cod_uai`, `ville_etab`, `dep_lib`, `region_etab_aff`, `acad_mies`, `Fili`, `capa_fin`, `voe_tot`, `Taux_acces_ens`, `pct_bours`, `pct_BG`, `pct_BT`, `pct_BP`, `domaines`, `double_cursus`, `cod_aff_form`, `lien_parcoursup`, `selectivite`, `statut_etablissement`, `cout_indicatif`, `cout_scolarite_onisep`, `apprentissage`, `internat`, `partiellement_a_distance`, `amenagement_sportif`, `epreuves_selection`, `latitude`, `longitude`.
- **Source** : Parcoursup 2025 (MESR, Licence Ouverte), via `scripts/prepare_parcoursup.py` ; infos établissement : carte Parcoursup 2026 ; `cout_scolarite_onisep` : Onisep.
- **Étiquette** : RÉEL (Parcoursup 2025). Sauf `domaines` : HYPOTHÈSE (mots-clés de `mots_cles_domaines.csv`). `cout_indicatif` : catégorie déduite du statut (« à vérifier » pour le privé).
- **Maintenu par** : Charles.

## metiers_onisep.csv
- **Rôle** : une ligne = un métier (1 138 lignes). Fiches métiers, métiers proches, lien vers les formations.
- **Clé** : `id_metier` (unique) ; `code_rome` (vide pour 207 métiers).
- **Colonnes** : `id_metier`, `metier`, `code_rome`, `niveau_acces_min`, `secteurs`, `centres_interet`, `description`, `quotidien`, `salaire_debutant`, `lien_onisep`, `source`, `domaines_secteurs`, `domaine_principal`, `origine_domaine`, `ambition_duree`, `riasec_rome`, `en_exterieur`, `contact_public`, `travail_projet_equipe`, `travail_autonome_isole`, `travail_physique`, `travail_bureau`, `horaires_atypiques`, `deplacements`, `international`, `secteur_public`, `alternance_possible`, `transition_ecologique`, `transition_numerique`, `emploi_cadre`, `emploi_reglemente`, `projets_recrutement_france_2026`, `projets_difficiles_france_2026`, `metier_qui_recrute`, `source_enrichissement`, `diplomes_vises`, `parcours_apres_bac`, `filieres_parcoursup`, `exemples_formations`, `nb_formations_onisep`, `origine_parcours`, `nb_formations_parcoursup`, `formations_parcoursup`.
- **Source** : Onisep, Idéo-Fiches métiers, MAJ octobre 2026 (data.gouv.fr) ; France Travail, ROME v4 (v462) et enquête BMO 2026 ; DARES table ROME→FAP 2021.
- **Étiquette** : RÉEL pour les fiches Onisep et les chiffres France Travail. HYPOTHÈSE : `domaine_principal` (déduit du code ROME ou des secteurs Onisep, voir `origine_domaine`), `parcours_apres_bac` quand `origine_parcours` = « déduit du niveau d'accès minimum », et `formations_parcoursup` (rapprochement automatique Onisep → Parcoursup, à vérifier).
- **Maintenu par** : Charles (à confirmer).

## centres_interet.csv
- **Rôle** : les 30 centres d'intérêt Onisep (« j'ai le sens du contact »), reliés aux métiers par leur libellé.
- **Colonnes** : `id_centre`, `centre_interet`, `riasec`, `statut_riasec`, `source`.
- **Source** : Onisep, tables de référence Idéo, octobre 2026.
- **Étiquette** : RÉEL (libellés) ; `riasec` : HYPOTHÈSE (équipe).
- **Maintenu par** : Charles (à confirmer).

## domaines.csv
- **Rôle** : les 7 domaines présentés après le quiz.
- **Colonnes** : `id`, `nom`, `codes_riasec`, `description`, `metiers`, `source_url`, `date_info`, `etiquette`.
- **Source** : équipe (`source_url` vide).
- **Étiquette** : HYPOTHÈSE.
- **Maintenu par** : Axel.

## cartes.csv
- **Rôle** : les 20 cartes du quiz à swiper.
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
- **Rôle** : petit bonus aux domaines selon les réponses du questionnaire intérêts.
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
- **Table « réponse du questionnaire → centre d'intérêt »** (`reponses_vers_centres.csv`, HYPOTHÈSE, colonnes `cle_question`, `reponse`, `id_centre`) : absente. Sans elle, le classement des métiers et des formations par centres d'intérêt affiche « Information à compléter ». Le bonus « métier cité » fonctionne.
- `regles_questionnaires.csv` (règles de proximité et contraintes) : absent ; facultatif, aucune règle n'est appliquée sans lui.
- `engine/metiers.py` (Charles) lit encore les anciens fichiers `reponses_vers_centres.csv` et `liens_metier_centre.csv` : à adapter par Charles.
- 4 347 formations sans domaine ; 207 métiers sans code ROME (pas de RIASEC officiel ni de conditions de travail).
