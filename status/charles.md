# Statut — Charles

Mis à jour le 28/11/2026 (branche `feature/charles-donnees`).

## Fait
- `scripts/prepare_parcoursup.py` → `data/formations.csv` : 14 252 formations (RÉEL, Parcoursup 2025, MESR), colonnes `domaines` et `double_cursus` (HYPOTHÈSE, mots-clés). Les infos établissement (public/privé, apprentissage, internat, GPS…, carte Parcoursup 2026) y sont maintenant fusionnées.
- `engine/metiers.py` : `metiers_proches(st.session_state, domaine, n=10)` — score = somme des `poids` de `liens_questionnaire_metiers.csv` (centres d'intérêt, colonnes métier, texte libre avec féminin/pluriel tolérés). Liens de poids 0 = notes (« À vérifier », « Info ») ; filtres `domaine_principal` et `ambition_duree` (≤ choix, durée vide gardée). Condition `emploi_cadre` corrigée dans le CSV : « égal à Oui » (au lieu de « non vide », qui comptait les « Non »).
- `engine/formations_proches.py` et son test : propriétaire Pablo (version de main gardée à la fusion du 27/11). `engine/metiers.py` garde `centres_touches()` et `regles_actives()` pour rester compatible avec sa version.
- Si des fichiers manquent : listes vides et `message_metiers()` / `message_formations()` = « information non disponible ».
- `formations.csv` : colonne `apprentissage` = « oui » quand la formation existe aussi en apprentissage dans le même établissement (2 570 formations) ; bonus apprentissage vérifiés (`test_bonus_apprentissage`).
- Fusion de origin/main : pytest 142 réussis, 4 en attente (tests de Pablo qui attendent `reponses_vers_centres.csv`).
- Pseudo obligatoire (étape 1) : `ETAPES_OBLIGATOIRES = {PSEUDO}` (pas de « Passer »), libellé « Pseudonyme », « Suivant » grisé tant que le pseudo est vide → « Choisis un pseudo pour continuer. » ; test `test_pseudo_obligatoire`. Petit changement dans les fichiers de Pablo (`app/main.py`, `engine/demarrage.py`), signalé. Fusion de origin/main : pytest 201 réussis, 7 ignorés.

- Refonte visuelle (sans toucher à engine/ ni data/) : thème clair/sombre (`.streamlit/config.toml`, #5B5BF0 + corail #FF7A59, contraste ≥ 4,5:1), polices Inter et Bricolage Grotesque **en local** (`app/static/fonts/`, OFL), CSS centralisée dans `app/style.py` (injectée par `st.html`), accueil avec bandeau + « Comment ça marche » + Bento Grid des 14 domaines, cartes métiers/formations avec étiquettes, Deploy/menu masqués, zones cliquables ≥ 44 px, animations coupées si prefers-reduced-motion. Vérifié : pytest 201 réussis, 7 ignorés ; captures de chaque page en 1280 px (clair et sombre) et 390 px.
- Précision de la formation (2e liste) sous « Ta situation actuelle » et sous chaque diplôme coché : `engine/precisions.py` + `app/precisions.py`, clé `st.session_state["diplome_detail"]`. Listes RÉELLES Parcoursup 2025 (BTS 118, BUT 36, licence 86, L.AS 46, CPGE 20, D.E 11, autres formations 28, grands domaines 5) ; listes de l'équipe HYPOTHÈSE dans `data/precisions_formations.csv` (CAP, familles de métiers, bac pro, écoles d'ingénieurs et de commerce, apprentissage). « Autre » → champ libre (60 car.). Vérifié : pytest 318 réussis, 7 ignorés ; appli lancée (health ok), écrans testés par AppTest.
- Critère « continuité » dans le score des métiers (avec accord) : +0,5 (HYPOTHÈSE) si une formation Parcoursup de la précision choisie (formation en cours ou diplôme obtenu) fait partie des formations reliées au métier ; pas pour la formation en cours si l'objectif est « Me réorienter ». `engine.precisions.formations_suivies` + paramètre facultatif `suivies` dans `criteres_metier`/`classer`. Vérifié : pytest 323 réussis, 7 ignorés ; appli lancée.
## Reste
- Bonus « domaine de tes métiers » ramené de +1 à +0,5 (`liens_questionnaire_formations.csv`) : il remontait des formations éloignées (ex. bijoutier → ingénierie).
- Tests sur `prepare_parcoursup.py` ; pages explorateur, formation, doubles diplômes.

## Attendu des autres
- **Axel** : vérifier `data/precisions_formations.csv` (listes écrites par l'équipe : CAP, bac pro, familles de métiers, spécialités d'écoles d'ingénieurs et de commerce).
- **Pablo** : `engine/score_metiers.py` : critère « continuité » ajouté (POIDS_CONTINUITE, paramètre facultatif `suivies`, clé `cods` dans `infos_formations`) ; `app/parcours.py` lui passe les formations suivies. 6 lignes ajoutées dans `app/main.py` (appels à `app/precisions.py` dans page_situation, page_diplomes, Passer, lancer_quiz, recommencer) ; aucune clé ni fonction renommée.
- **Pablo** : la refonte touche tes fichiers `app/style.py`, `accueil.py`, `main.py`, `parcours.py`, `questionnaire.py`, `opportunites.py` (présentation seulement, clés et fonctions inchangées) : à relire avant merge.
- **Pablo** : valider le pseudo obligatoire (tes fichiers `app/main.py`, `engine/demarrage.py`).
- **Pablo** : intégrer `liens_questionnaire_formations.csv` et `metiers_onisep.formations_parcoursup` dans `formations_proches.py` (message envoyé) ; brancher `engine/metiers.py` dans les pages ; afficher `message_*()` si non `None`, et `st.caption(source_metiers())`. Les clés `st.session_state` sont celles des questionnaires de main.
- **Équipe** : les poids des liens questionnaire → métiers/formations sont des HYPOTHÈSES à valider (ex. public +3 si le coût est un frein).
