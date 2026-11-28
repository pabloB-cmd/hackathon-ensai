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
- Âge obligatoire (étape 2) : `ETAPES_OBLIGATOIRES = {PSEUDO, AGE}` (pas de « Passer »), liste vide au départ (« Choisis ton âge »), « Suivant » grisé tant qu'aucun âge n'est choisi ; test `test_age_obligatoire` (échoue avec l'ancien code). « En emploi » : 2e liste « Dans quel secteur travailles-tu ? » (12 secteurs + Autre, `data/precisions_formations.csv`, HYPOTHÈSE à vérifier par Axel), stockée dans `diplome_detail`. Vérifié : pytest 326 réussis, 7 ignorés ; appli lancée, « Suivant » grisé sans âge vérifié dans le navigateur.
- Quiz de présentation : toutes les étapes obligatoires (`ETAPES_OBLIGATOIRES = set(ETAPES)`, plus de « Passer »), règles dans `engine.demarrage.reponse_valide` + `engine.precisions.precision_complete` (précision et « Autre » obligatoires dès qu'ils s'affichent), listes vides au départ (index=None, objectif compris), message sous « Suivant » grisé. Secteur « En emploi » : le code marchait, mais les serveurs Streamlit lancés avant le changement ne rechargent pas `engine/` (hors du dossier `app/` surveillé) → toujours relancer l'appli après un changement dans `engine/` ou `data/`. Vérifié : pytest 332 réussis, 7 ignorés ; parcours complet dans l'appli relancée (chaque « Suivant » grisé sans réponse, secteur affiché pour « En emploi »).
- « Ce que tu cherches » : `st.radio` (1 colonne, non répartissable) remplacé par 6 boutons dans `st.columns(2, gap="large")` (3 + 3), grandes zones (1,2 rem, padding 14×18 px, 14 px d'écart), choisi = bordure + fond violet + icône ✓ ; même clé `profil["objectif"]`, mêmes valeurs, « Suivant » grisé sans choix. Vérifié : pytest 333 réussis ; serveur relancé, 2 colonnes mesurées dans le navigateur.
- « Ce que tu cherches » : « Me spécialiser » et « Trouver une formation en alternance » supprimés de `OBJECTIFS` (4 restent : Première orientation, Me réorienter, Reprendre des études, Je ne sais pas encore), 2 + 2 en grandes cartes (88 px, 18 px d'écart). Aucune logique ne dépendait de ces 2 valeurs (seul « Me réorienter » est utilisé, par la continuité) ; un ancien profil avec une valeur supprimée doit re-choisir. Vérifié : pytest 334 réussis ; appli relancée.
## Reste
- Bonus « domaine de tes métiers » ramené de +1 à +0,5 (`liens_questionnaire_formations.csv`) : il remontait des formations éloignées (ex. bijoutier → ingénierie).
- Tests sur `prepare_parcoursup.py` ; pages explorateur, formation, doubles diplômes.

## Attendu des autres
- **Axel** : vérifier `data/precisions_formations.csv` (listes écrites par l'équipe : secteurs d'emploi, CAP, bac pro, familles de métiers, spécialités d'écoles d'ingénieurs et de commerce).
- **Pablo** : `OBJECTIFS` (engine/demarrage.py) passe de 6 à 4 valeurs (« Me spécialiser » et « Trouver une formation en alternance » supprimés, aucune logique ne les utilisait) ; ton test `test_ages_et_objectifs` adapté. `page_objectif` (app/main.py) n'utilise plus `st.radio` mais des boutons en 2 colonnes ; toutes les étapes du quiz de présentation sont devenues obligatoires (`engine/demarrage.py` : `ETAPES_OBLIGATOIRES`, `reponse_valide`, `message_etape` ; `app/main.py` : pages et message sous « Suivant ») ; ton test `test_quiz_de_presentation_entierement_passe` remplacé par `..._sans_passer_parcours_minimal`. `engine/score_metiers.py` : critère « continuité » ajouté (POIDS_CONTINUITE, paramètre facultatif `suivies`, clé `cods` dans `infos_formations`) ; `app/parcours.py` lui passe les formations suivies. 6 lignes ajoutées dans `app/main.py` (appels à `app/precisions.py` dans page_situation, page_diplomes, Passer, lancer_quiz, recommencer) ; aucune clé ni fonction renommée.
- **Pablo** : la refonte touche tes fichiers `app/style.py`, `accueil.py`, `main.py`, `parcours.py`, `questionnaire.py`, `opportunites.py` (présentation seulement, clés et fonctions inchangées) : à relire avant merge.
- **Pablo** : valider le pseudo obligatoire (tes fichiers `app/main.py`, `engine/demarrage.py`).
- **Pablo** : intégrer `liens_questionnaire_formations.csv` et `metiers_onisep.formations_parcoursup` dans `formations_proches.py` (message envoyé) ; brancher `engine/metiers.py` dans les pages ; afficher `message_*()` si non `None`, et `st.caption(source_metiers())`. Les clés `st.session_state` sont celles des questionnaires de main.
- **Équipe** : les poids des liens questionnaire → métiers/formations sont des HYPOTHÈSES à valider (ex. public +3 si le coût est un frein).

## Nuit du 28/11 — quiz de cartes en swipe (travail autonome)

### Ce qui marche (vérifié)
- `app/swipe.py` : composant maison `st.components.v2` (HTML/CSS/JS inline, aucune ressource externe). Carte qui suit le
  geste (événements « pointer » : souris et doigt), penche (8° max), bandeau vert « J'aime 👍 » à droite, rouge
  « Pas pour moi 👎 » à gauche ; au-delà de 30 % de la largeur, la carte sort de l'écran et envoie `{id, choix}` ;
  en dessous, elle revient au centre. Flèches ← / → du clavier.
- `ecran_quiz()` : 2 gros boutons 👎 / 👍 (côte à côte, aussi sur mobile) puis « ⏭ Je ne sais pas » discret.
  Enregistrement inchangé : `st.session_state["reponses"][id] = "oui" / "non" / "passe"`, même `ordre_cartes`,
  même progression « X / 100 cartes », même « Voir mes résultats ». Moteur de Pablo non modifié.
- Secours : la carte texte Streamlit reste dans la page et n'est masquée que si le composant s'est signalé chargé
  (`data-swipe-pret` sur `<body>`) ; les boutons marchent toujours.
- pytest : 340 réussis, 7 ignorés (`tests/test_swipe.py` + 2 tests d'écran : 3 boutons, ordre, progression).
- Navigateur (serveur relancé, Chrome sans affichage, gestes simulés par événements « pointer ») :
  ordinateur 1280 px (souris) et mobile 390 px (tactile) — petit glissement → retour au centre ; 45 % à droite → oui,
  carte suivante, « 1 / 100 » ; 45 % à gauche → non ; flèches → et ← ; bouton 👍 ; « Je ne sais pas ». Page de
  résultats : la carte swipée à droite apparaît dans « Tu as aimé », pas celle swipée à gauche. Mode clair et sombre,
  police Bricolage Grotesque. Secours : sans le signal du composant, la carte texte réapparaît et 👎 fait avancer.

### Pas vérifié
- Sur un vrai téléphone (doigt réel, défilement vertical de la page pendant un swipe) : seulement simulé.
- Une vraie panne du composant (JS qui plante) : seul le mécanisme de secours a été testé (attribut retiré à la main).
- Les lecteurs d'écran (la carte a un `aria-label`, mais rien n'a été testé avec un lecteur).

### Décisions prises seul
- `st.components.v2` (intégré à Streamlit 1.67) plutôt que l'ancien v1 : pas de fichier à servir, pas de build.
- Une instance de composant par carte (`key=swipe_<id>`) : chaque carte repart propre ; l'écouteur clavier est retiré
  à la fermeture.
- Garde contre les doubles réponses : `enregistrer_reponse` refuse une carte déjà répondue ; un message du composant
  qui parle d'une autre carte est ignoré.
- Bouton 👎 à gauche et 👍 à droite (même sens que le swipe) ; libellés des boutons inchangés (les tests de Pablo
  cliquent dessus).
- Le swipe n'a que 2 sens ; « passe » seulement par son bouton.
- **Pas de fusion de `main`** : `git merge-tree` annonce un conflit dans `tests/test_app.py` avec le code de Pablo ;
  tu avais demandé de voir les conflits avant de les résoudre.
- **Travail dans un worktree séparé** (`../hackathon-ensai-swipe`) : vers 04:07, le dossier principal a été basculé
  sur `main` par quelqu'un ou un autre outil (commits « messs » et « mm » poussés sur `main`, dont
  `data/raw/fr-esr-parcoursup.csv` normalement ignoré). Je n'ai rien changé à `main`.
- Serveur http://localhost:8502 relancé depuis le worktree (ta branche à jour).

### À tester demain matin
1. Ouvre http://localhost:8502 sur ordinateur : swipe à la souris, flèches ←/→, boutons.
2. Sur ton téléphone (même Wi-Fi : http://<IP du PC>:8502) : swipe au doigt, et vérifie que la page défile encore
   verticalement.
3. Regarde si tu veux fusionner `main` dans ta branche : conflit à résoudre dans `tests/test_app.py` (je peux le faire
   avec toi).
4. Le dossier principal `hackathon-ensai` est sur `main` (pas sur ta branche) : `git checkout feature/charles-donnees`
   là-bas, ou supprime le worktree (`git worktree remove ../hackathon-ensai-swipe`) une fois le travail récupéré.
5. Signaler à Pablo : `data/raw/fr-esr-parcoursup.csv` a été commité dans `main` (commit « messs »).

## 28/11 matin — fusion de origin/main
- Fait : dossier principal remis sur `feature/charles-donnees`, worktree `../hackathon-ensai-swipe` supprimé (tout était commité et poussé).
- Fusion de `origin/main` (QCM général de Pablo, `app/qcm.py`, `engine/questionnaires/general.py` et `lieu.py`, retrait des `.pyc`).
- Conflit `tests/test_app.py` : les tests des deux côtés sont gardés. Le parcours mène désormais présentation → `qcm` → swipe, et le bouton s'appelle « Continuer → ».
  - Mes tests ont été adaptés à ce nouveau label et à l'écran `qcm`.
  - Les tests de Pablo cliquaient « Passer », qui n'existe plus depuis que les étapes sont obligatoires. Ils remplissent maintenant chaque étape, sans assertion supprimée. Cela touche aussi le helper `jusqu_au_qcm` de `tests/test_parcours_general.py`.
- pytest : 343 réussis, 7 ignorés.
- Pas vérifié : l'enchaînement QCM → swipe dans un vrai navigateur (couvert seulement par AppTest).
- Attendu de Pablo : relire l'adaptation de `jusqu_au_qcm` ; `data/raw/fr-esr-parcoursup.csv` est suivi dans main alors que data/raw/ est censé être ignoré.

## 28/11 — thème « cahier d'école » sobre (accueil) + QCM obligatoire + questions en cartes
### Fait
- **Thème, palette sobre** (`app/style.py`, `.streamlit/config.toml`).
  - Fond ivoire #F7F5F0, encre #1F2A44, gris #5A5F66, bordeaux #7A2E3A (boutons), sapin #2F5D50 (validation). La sélection est sable #E9E2D0 avec un bord encre.
  - Mode sombre : bleu nuit #161B26, ivoire #ECE8DF, accents éclaircis (bordeaux #D98C99, sapin #7FBFA9).
  - Le quadrillage est à 3,5 % d'opacité. Plus de jaune, de rouge vif ni d'éléments penchés.
  - Contrastes WCAG AA vérifiés dans le navigateur : texte ≥ 5,9:1 (clair) et ≥ 6,0:1 (sombre) ; bordures des champs ≥ 3:1.
  - **Seul l'accueil est retouché en détail** : en attente de validation avant d'appliquer partout.
- **Polices** : Caveat (titres) et Atkinson Hyperlegible (texte) dans `app/static/fonts/`, avec le texte complet des licences OFL. Inter et Bricolage sont supprimées. Le texte courant fait ≥ 17 px.
- **QCM « Quelques questions sur toi » : les 9 questions sont obligatoires.**
  - « Suivant » / « Lancer le swipe » est grisé sans réponse, avec « Réponds à cette question pour continuer. » dessous.
  - Plus aucun « Passer », ni « ⏭ Passer tout le questionnaire ».
  - « Autre » coché dans les matières : le champ « Précise « Autre » » doit être rempli. Le texte est gardé dans `w_q_autre_<clé>`, effacé par « Recommencer ».
  - La règle est dans `app/obligatoire.py`. Elle reprend `MESSAGE_REPONSE` (engine/demarrage.py) et `est_vide` (commun.py).
- **Questions 3, 4, 5 et 9 en grandes cartes 2 colonnes**, comme « Ce que tu cherches » : `app/choix_cartes.py`, CSS commune avec `choix_objectif`. Mêmes clés et mêmes valeurs qu'avant : le score ne change pas.
- **Modifications dans `app/qcm.py` (Pablo)**, minimales, rien n'a été renommé :
  - imports ;
  - constante `QUESTIONS_EN_CARTES` ;
  - une branche `choix_cartes` dans `widget_question` ;
  - dans `ecran_qcm` : `champ_autre`, bouton `disabled`, message, bouton « Passer » et « Passer tout » retirés ;
  - la légende ne dit plus « facultatif ».
  - `_effacer` n'est plus appelée mais je l'ai gardée. Le bloc « Lieu » reste facultatif.
- **Tests**
  - Nouveau fichier `tests/test_qcm_obligatoire.py` (18 tests) : chaque question bloquée sans réponse puis débloquée, la colonne de droite des questions 3, 4, 5 et 9, « Autre », Précédent, Recommencer.
  - `tests/test_parcours_general.py` (Pablo) : les clics sur « Passer » ou « Passer tout » sont remplacés par une réponse.
  - **Une assertion de Pablo a été modifiée, pas supprimée** : `matieres_difficiles is None` devient `== ["Philo"]`, car « Passer » qui effaçait la réponse n'existe plus.
- pytest : 361 réussis, 7 ignorés.
- Navigateur, après redémarrage complet du serveur : parcours complet de l'accueil aux résultats en clair, en sombre et à 390 px. Les cartes font 88 px avec 18 px d'écart, et 2 colonnes sur ordinateur (empilées sur mobile, comme l'objectif).
### Reste
- Appliquer la palette sobre aux autres pages et aux fiches du swipe après validation de l'accueil. En attendant, la carte du swipe utilise la police système, car Inter et Bricolage ont été retirées.
### Attendu des autres
- Pablo : relire les changements de `app/qcm.py`.
  - `general.OBJECTIF` et la doc de `general.py` / `commun.py` disent encore « facultatif » ; je retire ce mot à l'affichage seulement, sans toucher à engine/.
  - « Quelles matières trouves-tu difficiles ? » est maintenant obligatoire, mais n'a pas d'option « Aucune » : à ajouter de son côté s'il le juge utile.

## 28/11 — un seul questionnaire continu (présentation + QCM), cartes partout, sans phrases d'aide
### Fait
- **Fusion** : la présentation et le QCM « Quelques questions sur toi » forment un seul questionnaire.
  - Même titre « 🧭 Quiz de présentation », une seule barre « Question X / N » (14 questions, 15 avec les spécialités).
  - Un seul bouton « Suivant → » : plus de « Continuer → », plus d'intro du QCM. Après la dernière question, on arrive directement au swipe.
  - En interne, le QCM reste l'écran `"qcm"` de Pablo, mais il est affiché comme la suite de la même page. « ← Précédent » depuis sa 1re question revient à « Ce que tu cherches ».
- **Clés session_state et valeurs inchangées** : `profil["age"/"categorie"/"situation"/"specialites"/"diplomes"/"objectif"]` et les 9 clés du QCM. Le score n'est pas modifié.
- **Phrases d'aide supprimées** :
  - sous le pseudo ;
  - « Listes officielles… » ;
  - les sources sous les listes de précision (elles restent dans engine/precisions.py) ;
  - « Liste officielle des 13 spécialités… » et « Plusieurs choix possibles… » ;
  - « Tes réponses restent sur ton appareil… » ;
  - l'intro du QCM, les 9 « 💡 Pourquoi on te demande ça ? » et « On ne demande jamais… ».
  - Gardés : le message sous le bouton grisé, l'erreur de pseudo et l'avertissement « Aucun diplôme ».
- **Mise en forme**
  - Titres de questions en Lora (OFL, `app/static/fonts/lora.woff2` et `OFL-lora.txt`), 1,5rem, bleu encre ; réponses en Atkinson, 1rem.
  - Toutes les questions à choix utilisent `app/choix_cartes.py` : âge, catégorie de situation, spécialités (2 colonnes imposées, maximum 2 ou 3), objectif, et les 9 questions du QCM.
  - Gardés en liste avec recherche : « Précise » de la situation, les précisions de formation et les diplômes (choix de Charles).
  - Les cartes ont une hauteur automatique, sans troncature ni « … », avec 12 px d'écart. Une réponse de plus de 45 caractères fait passer la question en 1 colonne : c'est le cas de « As-tu besoin de gagner ta vie rapidement ? ».
- **Fichiers de Pablo** (modifications minimales, rien de renommé) :
  - `app/main.py` : en-tête et pied communs, cartes, phrases retirées. Constantes devenues inutiles mais gardées : `MESSAGE_CONFIDENTIALITE`, `SOURCE_REFERENTIELS`.
  - `app/qcm.py` : numérotation continue, cartes pour toutes les questions du QCM (`QUESTIONS_EN_CARTES` = toutes), phrases retirées. Le bloc « Lieu » est inchangé.
  - `engine/` : aucun changement.
- **Mes fichiers** : `app/questionnaire_continu.py` (nouveau : titre, barre, titre de question, pied), `app/choix_cartes.py`, `app/precisions.py`, `app/style.py`, `.streamlit/config.toml`.
- **Tests**
  - `tests/test_app.py`, `tests/test_parcours_general.py` (Pablo) et `tests/test_qcm_obligatoire.py` sont adaptés.
  - « Continuer » et « Lancer le swipe » deviennent « Suivant ». Le texte de progression attendu « Question i / 9 » devient la numérotation continue.
  - Les deux assertions qui vérifiaient l'affichage d'une source sous une liste vérifient maintenant son absence.
  - Nouveaux tests : numérotation continue, aucune phrase d'aide, 1 colonne au-delà de 45 caractères, maximum de spécialités, choix multiple en cartes.
  - pytest : 369 réussis, 7 ignorés.
- **Navigateur**, après redémarrage complet : parcours complet en clair, en sombre et à 390 px. Chaque carte a été mesurée : aucune réponse coupée ni débordante. La question 15 se lit en entier, sur 2 lignes en mobile.
### Reste
- Palette sobre sur les autres pages et sur les fiches du swipe : toujours en attente de la validation de l'accueil.
### Attendu des autres
- Pablo : relire `app/main.py` et `app/qcm.py` (liste ci-dessus). `navigation.py` nomme encore l'écran `qcm` « Questions sur toi » (fichier non modifié).

## 28/11 après-midi — domaines en %, métiers, formations, écoles proches, police Source Sans 3
### Fait
- **Domaines** (`engine/compatibilite.py`, `app/main.py`)
  - Avant 10 cartes (⏭ = demi-carte, règle actuelle), l'écran est bloqué : « Encore X cartes pour voir tes domaines », avec « ← Continuer à swiper » et « ↺ Recommencer ».
  - Compatibilité relative (HYPOTHÈSE) : 100 × (score − min) / (max − min), donc 100 % pour le meilleur domaine.
  - Affichage : toujours les 3 meilleurs, plus tous les autres à 75 % ou plus. Sur 300 profils simulés, la médiane est de 3 domaines à 75 % ou plus et 52 % des profils n'en affichent que 3.
  - Carte courte : emoji, nom, 1re phrase, % avec « HYPOTHÈSE », « En savoir plus » (détail au clic), « Voir les métiers → ».
- **Métiers** (`app/parcours.py`) : 10 au maximum (plus de « Voir plus »), triés par compatibilité, % sur chacun (relatif au meilleur métier du domaine, HYPOTHÈSE).
- **Formations d'un métier** : les 10 qui ont le plus d'établissements différents en France (`cod_uai` dans formations.csv, RÉEL), sans doublon. Le tri par QCM du moteur de Pablo reste en place (tests de Pablo inchangés), mais l'écran affiche les plus courantes.
- **Bloc « 📍 Trouver les écoles près de chez moi »** (`app/lieu.py`, `engine/localisation.py`)
  - Sur la page formation, sous les infos. Plus sur la fiche métier : chaque formation y a un bouton « Voir la formation → ».
  - Facultatif, mais toutes les questions deviennent obligatoires une fois le bloc commencé. Clés `geo_*` inchangées.
  - **Département au lieu du code postal**, comme convenu : la base La Poste (data.gouv) n'a pas de coordonnées GPS.
  - Départ = centre du département = moyenne GPS de ses formations (HYPOTHÈSE). Distance à vol d'oiseau en km.
  - Trajet → distance maximum : 25 km / 60 km / pas de limite (HYPOTHÈSE validée). « Autre région : Non » → même région seulement. Si rien ne passe les filtres, les 10 plus proches restent affichés.
  - 10 établissements au maximum, les plus proches d'abord, avec une colonne « Distance (km) ». Sans bloc rempli : « Indique ta localisation pour voir les écoles près de chez toi. ».
  - Barre latérale : bouton « 📍 Trouver les écoles près de chez moi ». Il ouvre la formation choisie (bloc ouvert), sinon le nouvel écran `lieu`, qui ne contient que le bloc.
- **Police** : une seule, Source Sans 3 (OFL, `app/static/fonts/source-sans-3.woff2` et `OFL-source-sans-3.txt`), en 400, 600 et 700. Caveat, Lora et Atkinson sont supprimées, y compris dans la carte du swipe. Titres de questions en 600 / 1,4rem, réponses en 400 / 1rem.
- **Fichiers de Pablo** (modifications minimales, rien de renommé) :
  - `app/main.py` : écran bloqué, cartes de domaine, écran `lieu` ;
  - `app/parcours.py` : métiers, formations, page formation ;
  - `app/barre_laterale.py` : 3e bouton.
  - `engine/` de Pablo et `app/qcm.py` : non modifiés. `bloc_lieu` de `app/qcm.py` n'est plus appelé (gardé).
- **Tests** : `tests/test_app.py` et `tests/test_parcours_general.py` adaptés (écran bloqué, % au lieu de « 1er / 2e / 3e », « Voir les métiers », « Voir la formation », bloc Lieu complet), plus un nouveau fichier `tests/test_compatibilite_lieu.py`. pytest : 376 réussis, 7 ignorés.
### Non fait
- Code postal → commune : la base officielle La Poste n'a pas de coordonnées GPS, donc on demande le département (décision de Charles).
### Attendu des autres
- Pablo : relire `app/main.py`, `app/parcours.py` et `app/barre_laterale.py`.

## 28/11 (avant 12h05) — série « CapOrient » (autonomie, décisions notées ici)
### Partie 1 — Logo et emojis : fait
- `app/static/logo.png` : `st.logo` (haut de la barre latérale), `page_icon` (favicon), `page_title="CapOrient"`. Sur l'accueil : le logo remplace l'étiquette « 🧭 Chemins », avec le slogan « Swipe, trouve ton cap. » dessous.
- Emojis retirés des titres, boutons et menus : Mes pistes, Mes opportunités, Trouver une école près de chez moi, Je ne sais pas, Voir mes résultats, Recommencer, Quiz de présentation, titre « Métiers : … », repères de l'accueil. Gardés : 👍 / 👎 du swipe.
- Décision : l'emoji de chaque domaine reste dans sa carte de résultat (c'est un contenu, pas un titre ni un bouton).
- Fichiers de Pablo touchés : `app/main.py`, `app/accueil.py`, `app/barre_laterale.py`, `app/opportunites.py`, `app/qcm.py`, `app/parcours.py` (libellés seulement). Les tests sont adaptés aux nouveaux libellés.
### Partie 2 — Liste des métiers : fait
- Une grande carte horizontale pleine largeur par métier : nom, « Compatibilité X % », une phrase (la 1re de la description Onisep, en entier), bouton « + » à droite vers la fiche. Le badge du domaine, la durée et la ligne « Pourquoi » sont retirés.
- Les 10 meilleurs métiers, puis « Voir les autres métiers (+N) », qui affiche tout le reste (clé `nb_metiers_<domaine>` de Pablo).
- Test adapté : la continuité (BUT suivi) se vérifie maintenant par l'ordre des métiers, puisque la ligne « Pourquoi » n'est plus affichée.
### Partie 3 — Fiche métier : fait
- Ordre : « Présentation du métier » (2 à 3 phrases entières, environ 5 lignes), « Pourquoi ça pourrait te plaire », « Salaire », « Les formations pour y arriver » (grille des 10 formations et bouton « Voir la formation → »).
- « Pourquoi » : les raisons du moteur de Pablo (`classer`, swipe et QCM) réécrites en phrases par `engine/redaction.py`. Rien n'est inventé.
- Salaire : « Début de carrière » = colonne `salaire` de metiers.csv (renseignée pour les 370 métiers, fichier de l'équipe).
  - Le salaire avec de l'expérience n'existe dans aucun fichier.
  - Décision : `data/salaires_a_verifier.csv` est créé **vide** (en-têtes seulement), à remplir par Axel. Ses lignes seront affichées « (estimation) ». Je n'ai inventé aucun chiffre.
- Retirés : les encadrés Recrutements 2026 et Recrutements difficiles, « Le marché du travail », « Types de formation », la ligne « Pourquoi » et le 📍 des cartes formation.
- Une seule note de sources en bas de la fiche.
- Nouveau fichier : `tests/test_redaction.py`.
### Partie 4 — Fiche formation : fait
- « La formation en bref » : Emploi du temps type, Matières clés, Volume de travail (léger / moyen / intense), Sélectivité (taux d'accès Parcoursup 2025 RÉEL, selon l'établissement), Profil attendu, Passerelles possibles, Autres débouchés.
- Les contenus sont rédigés PAR TYPE (Fili) dans `data/fiches_formations.csv` (« HYPOTHÈSE de l'équipe — à vérifier par Axel »), avec `engine/fiches_formations.py` pour les lire. Rien de propre à un établissement. Décision : pour le type « Autre formation », on affiche seulement la sélectivité et « information non disponible ».
- Encadrés gardés : Type, Durée. Le taux d'accès passe dans « Sélectivité ».
- Établissements : le tableau existant (taux d'accès, lien Parcoursup, distance) s'affiche seulement si le questionnaire de localisation est rempli, et il est filtré selon les réponses. Sinon : « Remplis « Trouver une école près de chez moi » pour voir les établissements », avec un bouton vers l'écran `lieu`.
- Le bloc n'est plus sur la page formation. L'écran `lieu` renvoie vers la formation choisie une fois rempli. Le bouton de la barre latérale mène toujours à l'écran `lieu`.
### Partie 5 — « Trouver une école près de chez moi » : fait
- Accessible seulement quand le quiz de présentation est fini ET qu'au moins 10 cartes ont été swipées (⏭ = demi-carte). Sinon, le bouton de la barre latérale est grisé avec « Termine le quiz et swipe au moins 10 cartes ».
- Écran `lieu` (`app/lieu.py`) : une question par écran, même mise en forme que le quiz, toutes obligatoires (« Suivant » grisé, message).
  1. Département : liste avec recherche.
  2. Ville : communes du département présentes dans Parcoursup, avec recherche. Pour Paris, la question est sautée. Décision : Lyon et Marseille sont regroupées sans arrondissement, pour qu'on n'ait pas à le choisir.
  3. Rester chez ses parents ou quitter le domicile.
  4. Logement (louer ou CROUS) : seulement si l'élève part.
  5. Temps de transport.
  6. Bibliothèque universitaire.
  7. Formations équivalentes ailleurs.
- Clés de Pablo gardées : `geo_departement`, `geo_rester_parents` (déduite : « Oui » / « Non »), `geo_temps_trajet_max`, `geo_equivalent_ailleurs`. Nouvelles clés : `geo_ville`, `geo_domicile`, `geo_logement`, `geo_bu`, `geo_distance_max`. La question « autre région » n'est plus posée (pas dans la liste demandée) : le filtre de région reste dans le code, sans être utilisé.
- Distance : depuis le centre de la ville (moyenne GPS de ses formations), sinon depuis le centre du département (HYPOTHÈSE).
- Bibliothèque universitaire (HYPOTHÈSE) : les données ne le disent pas, donc les formations universitaires (licence, L.AS, PASS, BUT) comptent comme « avec BU ». Si l'élève en veut une, seules ces formations sont gardées (s'il n'y en a aucune, on garde tout).
- Résultats : filtre « Distance maximum » 5 / 25 / 50 / 100 / 200 km / Sans limite. Prérempli (HYPOTHÈSE) :
  - chez les parents : selon le trajet (< 30 min → 25 km, 1 h → 50 km, plus → 100 km) ;
  - si l'élève part : louer → sans limite, CROUS → 200 km.
- Les questions de Pablo (`engine/questionnaires/lieu.py`) ne sont pas modifiées. Les logements CROUS ne sont pas dans les données : la réponse sert seulement au filtre prérempli.
- Nouveau fichier `tests/test_lieu_questionnaire.py`, tests existants adaptés. pytest : 383 réussis, 7 ignorés.
### Partie 6 — « Mes aides financières » : fait
- Le bouton de la barre latérale (même clé `menu_opportunites`) s'appelle « Mes aides financières » et ouvre le nouvel écran `aides` (`app/aides.py`, ajouté à `ECRANS_MENU` dans `app/navigation.py`, avec « ← Revenir »).
- Décision : l'écran « Mes opportunités » de Pablo n'est plus dans le menu, mais il n'est pas supprimé (toujours enregistré dans `ECRANS`, tests gardés).
- 7 questions obligatoires en cartes : âge, statut, logement, revenus des parents (ordre de grandeur, sans montant demandé), frères et sœurs à charge, distance du domicile, alternance. Les aides s'affichent seulement quand tout est rempli.
- Les aides PROBABLES viennent de `data/aides.csv` (« HYPOTHÈSE de l'équipe, à vérifier par Axel », conditions simplifiées, AUCUN montant ni barème) : bourse CROUS, APL / ALS de la CAF, aide à la mobilité Parcoursup, Visale, aide au permis pour les apprentis, et le simulateur 1jeune1solution.
- Chaque aide a une phrase d'explication, « Éligibilité probable, à confirmer » et le lien du simulateur officiel.
- Les réponses « revenus » et « frères et sœurs » ne filtrent rien (pas de barème inventé) : seul le simulateur officiel calcule.
- Nouveau fichier `tests/test_aides.py`. pytest : 387 réussis, 7 ignorés. Lancement rapide : page, logo et police servis (HTTP 200).

### Bilan avant 12h05
- **Fait** : les 6 parties, chacune commitée et poussée séparément sur `feature/charles-donnees`, sans merge.
- **Pas fait / limites**
  - Salaire avec de l'expérience : absent des données, donc `data/salaires_a_verifier.csv` est vide, à remplir par Axel.
  - Logements CROUS et bibliothèques universitaires : absents des données (règles HYPOTHÈSE).
  - Liens et règles des aides : à vérifier par Axel.
  - Pas de parcours complet dans le navigateur ni de capture (consigne).
- **À tester par Charles**
  1. Logo dans la barre latérale, sur l'accueil et dans l'onglet (favicon).
  2. Plus aucun emoji dans les titres, boutons et menus, sauf 👍 / 👎.
  3. Métiers d'un domaine : cartes pleine largeur, « + », « Voir les autres métiers ».
  4. Fiche métier : 4 sections dans l'ordre, une seule note de sources en bas.
  5. Fiche formation : rubriques, puis bouton vers « Trouver une école ».
  6. Questionnaire de localisation : avec Paris, Lyon et un départ du domicile (question logement).
  7. Filtre de distance sur une formation.
  8. « Mes aides financières » avec un profil étudiant puis un profil apprenti.
  9. Affichage en mode sombre et sur mobile.
### Retouches
- « Mes aides financières » : les questions sur les revenus des parents et la fratrie sont supprimées, car elles ne changeaient aucun résultat. Il reste 5 questions, et chacune sert au moins à une règle de `data/aides.csv` (test `test_pas_de_question_inutile`).
- Fiche métier : un salaire avec de l'expérience vide n'affiche rien (aucun « à compléter »). C'était déjà le cas ; un test le vérifie maintenant.
- pytest : 388 réussis, 7 ignorés.

## 28/11 (avant 12h00) — 4 corrections
### 1. Filtre de distance strict : fait
- Bug corrigé : quand aucun établissement n'était dans le rayon, les 10 plus proches s'affichaient quand même. Le filtre est maintenant STRICT et compare la distance exacte (avant arrondi) : 1 établissement → 1 ligne ; 0 → pas de tableau.
- Titre fidèle : « N établissements à moins de X km » (« : les 10 plus proches » s'il y en a plus de 10).
- Rayon vide : « Aucun établissement à moins de X km. », puis les formations équivalentes (même type et même filière, autre intitulé) DANS le même rayon, signalées comme « Ce ne sont PAS la formation choisie ». Sans équivalente : « Rien à moins de X km. Essaie un rayon plus grand. »
- Décision : si l'élève a répondu « Non » aux formations équivalentes, on n'en propose pas.
- Décision : `_formations_equivalentes` de Pablo (basée sur le département) n'est plus appelée sur cette page, mais elle n'est pas supprimée.
- La bibliothèque universitaire filtre seulement s'il reste au moins un établissement dans le rayon.
- Tests ajoutés dans `tests/test_lieu_questionnaire.py` : à 5 km, aucune ligne au-delà ; 0 résultat → pas de tableau et le bon message.
### 2. Logo sur fond transparent : fait
- `scripts/logo_transparent.py` (Pillow et numpy) crée `app/static/logo_transparent.png` et `app/static/logo_sombre.png` à partir de `logo.png`, qui est gardé tel quel.
- Détourage sans halo : chaque pixel est vu comme un mélange « couleur du logo + blanc » (indigo, lavande, bleu nuit). La part de blanc devient de la transparence. Aucun pixel semi-transparent quasi blanc ne reste.
- Version sombre : le bleu nuit (« Cap » et le slogan) devient gris clair.
- Accueil : balise `<picture>` (version sombre si `prefers-color-scheme: dark`). Barre latérale : `st.logo` avec la version transparente, remplacée par la version sombre en CSS en mode sombre (`stSidebarLogo`). Favicon : version transparente.
### 3. Âge et situation en liste déroulante : fait
- `app/main.py` : l'âge et la catégorie de situation sont de nouveau des `st.selectbox` (via `champ` de Pablo), `index=None`, avec « Choisis ton âge » / « Choisis ta situation ». « Suivant » reste grisé tant que rien n'est choisi.
- Mêmes options, mêmes clés (`profil["age"]`, `profil["categorie"]`), mêmes valeurs. Changer de catégorie efface toujours la situation précise et les spécialités.
- Les questions de précision (formation, secteur d'emploi) s'affichent toujours sous la situation (tests).
- Les spécialités et l'objectif restent en cartes. Tests adaptés.
### 4. Fiche formation rédigée : fait
- La grille de petits blocs est remplacée par un court article sans cadres, avec des intertitres sobres et des paragraphes de 3 à 5 lignes : « À quoi ressemble une semaine », « Ce que tu vas apprendre », « Le rythme » (« Rythme léger / moyen / intense », puis ce que ça veut dire concrètement), « Pour y entrer » (taux d'accès Parcoursup 2025 RÉEL, puis profil et attendus), « Et après ? ».
- En haut : Type et Durée seulement. En bas de la présentation : une seule petite note de sources.
- `data/fiches_formations.csv` est réécrit et enrichi, toujours PAR TYPE (10 types) et « à vérifier par Axel ». Seulement des fourchettes (« environ 28 à 33 heures »), rien de propre à un établissement.
- Décision : pour le type « Autre formation », on affiche « Pour y entrer » (taux d'accès réel) et « information non disponible » pour le reste.
- pytest : 392 réussis, 7 ignorés.

### Bilan (avant 12h00)
- Les 4 corrections sont faites, chacune commitée et poussée séparément, sans merge.
- À tester par Charles :
  1. Une formation à 5 km, puis à 25 km : aucune ligne au-delà du rayon, et un titre qui donne le nombre réel.
  2. Un rayon vide : message, puis formations équivalentes ou « Essaie un rayon plus grand ».
  3. Le logo en clair et en sombre (accueil et barre latérale).
  4. L'âge et la situation en liste déroulante, avec les précisions qui s'affichent toujours.
  5. La fiche formation rédigée d'un BTS, d'une licence et d'une CPGE.
