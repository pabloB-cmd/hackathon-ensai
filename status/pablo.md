# Statut Pablo

**27/11 — étape 1 (squelette)** sur `pablo-app`
- Fait : structure du repo, `app/main.py` (démarrage → quiz 6 cartes SIMULÉ → scores par type), `engine/profil.py` + tests.

**27/11 — étape 2 (3 domaines expliqués)**
- Fait : écran résultat avec 3 domaines (description, raisons tirées des cartes 👍, métiers, source), cas « aucun 👍 », scores dans « Comment c'est calculé ? ». 11 tests OK.
- Données d'Axel (`cartes.csv`, `domaines.csv`) conformes au § 4, non modifiées. `source_url` vide dans domaines.csv → affiché « information non disponible ».
- Suivant : page « chemins » + questions complémentaires.

**27/11 — étape 3 (nouvel écran de démarrage)**
- Fait : « Où en es-tu ? » = liste avec recherche niveau + filière (`engine/demarrage.py`) + « Autre » ; spécialités de 1re / terminale (voie générale) ; domaine pour la voie pro ; objectifs à choix multiples ; 3 questions libres facultatives.
- Mots-clés de `mots_cles_domaines.csv` dans les réponses libres : +0,5 / −0,5 par domaine (HYPOTHÈSE), expliqué dans les raisons. Quiz inchangé. 22 tests OK.
- Limite : les mots-clés sont faits pour des libellés de formations (« j'aime dessiner » ne déclenche rien). Idée pour Axel : une liste de mots du langage courant.

**27/11 — étape 4 (démarrage en 6 pages + « Affiner »)**
- Fait : démarrage en 6 pages (pseudo, formation, précisions selon la formation, niveau en tranches, envies, objectifs) avec barre de progression, Retour / Passer / Suivant ; réponses conservées en revenant en arrière. Écran facultatif « Affiner selon ta situation » après les résultats (région, mobilité, besoin d'argent, soutien familial, toujours « je préfère ne pas répondre »).
- `engine/affiner.py` : `criteres_filtrage()` (HYPOTHÈSE) → pour Charles : lire `criteres_filtrage(st.session_state["affiner"])` dans l'explorateur. Niveau dans `st.session_state["profil"]["niveau"]`.
- 34 tests OK + parcours complet testé avec `AppTest`.
- Limite : niveau et « Affiner » ne filtrent rien tant que l'explorateur n'existe pas. Noms de régions à faire correspondre (sans accents) à `region_etab_aff`.

**27/11 — étape 5 (mise en forme + résultats + barre latérale)**
- Fait : thème hors ligne (`.streamlit/config.toml`), CSS dans `app/style.py` (cartes arrondies + ombre, titres plus grands), mise en page large.
- Résultats : 1 grand bloc par domaine, 2 colonnes (emoji + nom + rang | description, métiers, types de formations, « pourquoi ce domaine te correspond » HYPOTHÈSE).
- Barre latérale « Affiner mon profil (facultatif) » après le quiz : 5 rubriques avec statut à faire / commencé / terminé → écran « Bientôt disponible ». Réutilisable : `from app.barre_laterale import afficher_barre_laterale` (pour Charles).
- 38 tests OK (dont parcours `AppTest` dans `tests/test_app.py`), appli lancée sans erreur.
- **Pour Axel** : ajouter une colonne `types_formations` (séparée par `;`) dans `domaines.csv` ; en attendant, affiché « information non disponible ».

**27/11 — étape 6 (5 questionnaires + Mes opportunités)**
- Fait : la barre latérale sert de menu (Mes pistes · 5 questionnaires avec statut ⚪🟡🟢 · Mes opportunités). Une question par écran, progression, Précédent / Passer / Suivant / Terminer plus tard, « Pourquoi on te demande ça », résumé « Ce qu'on retient de toi » + « Ce que ça change ». Ancien écran « Affiner selon ta situation » et « Bientôt disponible » retirés.
- Code : `engine/questionnaires/` (un fichier par questionnaire), `engine/opportunites.py`, `app/questionnaire.py`, `app/opportunites.py`. Q1 ajoute un petit bonus aux domaines (+ raison affichée). Départements et comptes de formations proches tirés de `formations.csv` (RÉEL).
- **Pour Charles** : réponses dans `st.session_state["<clé>"]` (ex. `geo_departement`, `famille_travailler`, `ambition_duree`). Plus simple : `criteres_filtrage(st.session_state.get("affiner", {}), st.session_state)` → `region`, `hors_region_ok`, `privilegier_courtes_alternance` + `departement`, `logement_possible`, `duree_max_annees`, `types_favorises` (codes Fili), `metiers_cites`. Attention : `region` vient de `region_etab_aff` (orthographe Parcoursup).
- **Pour Axel** : valider `data/bonus_profil.csv` et compléter `data/dispositifs.csv` (`pour_qui`, `lien_officiel`, `date_verification`) : sinon l'appli affiche « Information à compléter ».
- 111 tests OK, appli lancée sans erreur.

**27/11 — étape 7 (nouveau parcours + page d'accueil)**
- Fait : parcours Accueil → Quiz de présentation → Quiz → Mes 3 domaines → Métiers → Fiche métier → Établissements, piloté par `st.session_state["ecran"]` (`app/navigation.py`). Les 3 derniers écrans affichent « Bientôt disponible » (`app/bientot.py`). L'ancien écran `demarrage` s'appelle maintenant `presentation`.
- Barre latérale visible partout sauf sur l'accueil ; « Mes pistes » grisé tant que le quiz n'est pas fini. Questionnaires et « Mes opportunités » ramènent à l'écran d'où l'on vient.
- Accueil (`app/accueil.py`) : titre, accroche, bannière d'images lue dans `app/assets/` (dégradé si aucune), 7 domaines en cartes, bouton « Commencer ».
- Résultats : bouton « Voir les métiers de ce domaine → » ; le domaine choisi est dans `st.session_state["domaine_choisi"]`.
- **Pour Axel** : images de la bannière dans `app/assets/` (licence libre ou faites par l'équipe), une ligne par image dans `app/assets/sources.csv` — règles dans `app/assets/LISEZMOI.md`.
- **Pour Charles** : l'écran « Établissements d'une formation » est réservé (`ecran = "etablissements"`) si tu veux y brancher ta page.
- 114 tests OK, appli lancée sans erreur.

**27/11 — étape 8 (Quiz de présentation)**
- Fait : le démarrage devient « Quiz de présentation », une question par écran, toutes facultatives (Précédent / Passer / Suivant) : pseudo (20 car., lettres et chiffres), âge, situation à 2 niveaux, spécialités (seulement en 1re / Tle générale), diplômes (liste fermée), ce que tu cherches.
- Listes lues dans `data/referentiel_situations.csv` et `data/referentiel_diplomes.csv` (RÉEL, nomenclatures du ministère).
- Profil (`st.session_state["profil"]`) : `pseudo`, `age`, `categorie`, `situation`, `specialites`, `diplomes`, `objectif` (+ `texte_*` vides pour la compatibilité). Niveau, établissement et textes libres retirés ; passions, façon d'apprendre et ambitions restent dans les questionnaires.
- 120 tests OK (avec le `formations.csv` de Charles, voir ci-dessous).
- **Pour Axel** : vérifier les 2 référentiels. ⚠️ (résolu depuis) Ton commit `b38ab7a` (« Update formations.csv ») a remplacé les 14 252 formations Parcoursup par 82 lignes dans un autre format : l'appli plante dès le lancement (colonnes `Fili`, `dep_lib`… introuvables). À voir avec Charles.

**27/11 — étape 9 (nouvelles tables de données)**
- Fait : `docs/DONNEES.md` remplace `data/LISEZMOI_DONNEES.md` (rôle, colonnes, source, étiquette, mainteneur de chaque fichier + liens entre tables). Noms de fichiers/colonnes en constantes dans `engine/colonnes.py` ; colonne absente → « Information à compléter ».
- `engine/formations_proches.py` lit les nouvelles tables : liens formation → centres d'intérêt déduits de `metiers_onisep.csv` (centres_interet + formations_parcoursup). Bonus « métier cité » OK.
- 137 tests OK, 8 en attente ; appli lancée sans erreur.
- **Pour Charles** : `engine/metiers.py` lit encore `reponses_vers_centres.csv` et `liens_metier_centre.csv` (supprimés) : à adapter (les libellés de `metiers_onisep.centres_interet` correspondent 30/30 à `centres_interet.csv`). Tu peux réutiliser `engine/colonnes.py`.
- **Pour l'équipe** : la table « réponse du questionnaire → centre d'intérêt » est à refaire ; sans elle, le classement par centres d'intérêt affiche « Information à compléter ».

**27/11 — étape 10 (100 cartes, quiz arrêtable, menu verrouillé)**
- Fait : quiz de 100 cartes, ordre mélangé par tours (chaque bloc de 6 cartes couvre les 6 types RIASEC, `ordre_cartes` dans `engine/profil.py`). Compteur « 12 / 100 » + barre de progression. Bouton « 📊 Voir mes résultats » toujours visible ; sous 10 cartes, « Résultats peu fiables… » (sans bloquer). Bouton « ← Continuer à swiper » sur les résultats, recalculés à chaque retour.
- Barre latérale : 5 questionnaires + « Mes opportunités » 🔒 grisés tant que la présentation n'est pas finie ET moins de 10 cartes répondues (⏭ compte comme une réponse). `presentation_finie` dans `st.session_state`.
- 145 tests OK (8 en attente, inchangés), appli lancée sans erreur.
- Mise à jour : « ⏭ Je ne sais pas » pèse moins (constantes HYPOTHÈSE dans `engine/profil.py`) : 0,5 carte pour débloquer le menu (`cartes_comptees`) ; dans le score RIASEC, demi-réponse neutre (+0,5 carte vue, +0,25 👍). Sans aucun 👍, toujours aucune piste proposée. 149 tests OK.
- **Pour Axel** : j'ai ajouté 80 cartes (id 21 à 100) dans `data/cartes.csv` (ton fichier) : 17 R/I/A/S, 16 E/C, 13 à 16 par domaine, phrases courtes « Tu… ». Les 20 premières sont inchangées. **À relire.**

**27/11 — étape 7 (Métiers du domaine → Fiche métier → Formation)**
- Fait : 3 écrans dans `app/parcours.py`. Métiers : grille de cartes (nom + 1 phrase), **tous** les métiers du domaine (sans questionnaire : ordre alphabétique ; les questionnaires ne font que réordonner), « 💡 Pourquoi on te propose ça ». Fiche : 3 chiffres (salaire Onisep, recrutements 2026 et part jugée difficile, BMO 2026, avec source), 3 puces « Ce que tu fais » tirées du texte Onisep, formations en cartes triées. Formation : type, durée, taux d'accès, tableau des établissements triés (proche d'abord, apprentissage…).
- `engine/metiers.py` (Charles) : **ajouts seulement** (`metiers_du_domaine`, `fiche_metier`, `formations_du_metier`, `etablissements`, lecture de `liens_questionnaire_formations.csv`) ; `metiers_proches` inchangée, ses tests OK.
- Nouveau `data/durees_filieres.csv` (HYPOTHÈSE) : **Axel, à vérifier**. Distance en km : non disponible (seulement le département).
- 168 tests OK, appli lancée sans erreur.

**27/11 — diagnostic « aucune formation par métier »**
- Format des codes OK (texte, sans « .0 ») : les 490 métiers qui ont `formations_parcoursup` rempli trouvent tous au moins une formation. Les 648 autres (57 %) ont la colonne vide (surtout bac+5 et plus, concours, CAP).
- Ajouté dans `engine/metiers.py` : `normaliser_code` (retire les espaces et un « .0 » final, des deux côtés), par précaution. Tests : 100 % des codes existent dans formations.csv et au moins 40 % des métiers ont une formation (HYPOTHÈSE de seuil ; 50 % impossible aujourd'hui). 170 tests OK.
- **Pour Charles** : 648 métiers sans formation Parcoursup, et quelques domaines douteux (analyste SOC → sante, éducateur sportif → commerce_gestion, neurobiologiste → ingenierie_industrie).

**28/11 — passage à `metiers.csv` (370 métiers) et 14 domaines**
- Fait : tout le code lit `data/metiers.csv` (noms de colonnes dans `engine/colonnes.py`) ; `metiers_onisep.csv` et `data/LISEZMOI_DONNEES.md` supprimés (`git rm`). Accueil : les 14 domaines (emoji lu dans `domaines.csv`). Métiers d'un domaine : principal puis secondaires (« Touche aussi ce domaine »). Fiche métier : salaire, marché actuel, prévision fin d'études, types de formation, étiquetés « HYPOTHÈSE · source à compléter ».
- `domaines.csv` (Axel, prévenu) : `batiment_btp` + `industrie_fabrication` remplacés par `batiment_industrie` + `artisanat_metiers_manuels` (RIASEC, description, métiers cités : HYPOTHÈSE) pour coller à `metiers.csv`.
- `engine/metiers.py` et `engine/formations_proches.py` (Charles) adaptés : même méthode, colonnes lues via `colonnes.py`.
- 169 tests OK, 7 en attente (lien métier → formations Parcoursup).
- **Ce qui ne marche plus faute de données** : classement des métiers par centres d'intérêt et conditions de travail (105 + 28 lignes de `liens_questionnaire_metiers.csv`) ; formations Parcoursup précises d'un métier (`formationIds` = types génériques, pas des `cod_aff_form`) ; chiffres BMO 2026. Affiché « Information à compléter ».
- **Pour Axel** : source de `metiers.csv` ; cartes, `bonus_profil.csv`, `mots_cles_domaines.csv` pour les 7 nouveaux domaines (ils ne peuvent pas encore sortir du quiz).
- **Pour Charles** : table type de formation (`but_sd`…) → formations Parcoursup (Fili + libellé) ; `domaines` de `formations.csv` sur les 14 domaines.

**28/11 (suite) — 14 domaines, score des métiers, établissements par type**
- 14 domaines atteignables : `cartes.csv` (Axel, à relire) toujours 100 cartes et 16–17 par type ; 14 réaffectées + 16 réécrites (même type) → ≥ 4 cartes par domaine. Bonus « cartes » (`engine/profil.bonus_cartes`, ≤ +0,5, HYPOTHÈSE) : départage nature/ingénierie (même code RIE). Test : 👍 sur les cartes d'un domaine → il sort 1er, pour les 14.
- `bonus_profil.csv` : 15 lignes pour les nouveaux domaines. `mots_cles_domaines.csv` (Axel, à relire) : 14 domaines. `formations.csv` (Charles) : seule la colonne `domaines` recalculée par `scripts/recalculer_domaines.py` (nouveau ; sans domaine : 4 347 → 2 935).
- `data/types_formations.csv` + `engine/types_formations.py` : 95 types → formations (Fili + filière exacte + mots-clés, HYPOTHÈSE) ; 77 reliés, 18 sans équivalent Parcoursup (CAP, bac pro…). `formations_du_metier` (engine/metiers.py, Charles) s'en sert si `formations_parcoursup` est vide.
- `engine/score_metiers.py` : score = profil swipe + intérêts + motivations (salaire, stabilité) + durée + alternance + département + pratique/théorie + métier cité. Écran « Métiers du domaine » : Top 10, 1 ligne « Pourquoi », « Voir plus ».
- 200 tests OK, 7 ignorés ; appli lancée sans erreur.
