# Chemins : prompts de la phase finale (27/11 soir → 28/11)

## Le parcours de l'appli (nouveau plan)

1. **Accueil** : titre, accroche, photos, les 7 domaines en cartes, bouton « Commencer ».
2. **Quiz de présentation** : pseudo, âge, situation actuelle, diplômes obtenus, ce que je cherche. Uniquement des choix dans des listes officielles, pas de texte libre pour les diplômes et les formations.
3. **Quiz swipe** : jusqu'à 100 situations. L'élève peut arrêter quand il veut avec le bouton « Voir mes résultats ».
4. **Mes 3 domaines** : un clic sur un domaine ouvre sa liste de métiers, avec une phrase par métier.
5. **Fiche métier** : des données courtes et claires, pas de pavé de texte : missions, salaire, débouchés, évolution avec les technologies, formations pour y accéder.
6. **Formation** : la liste des établissements qui la proposent (Parcoursup).
7. **Barre latérale gauche** sur toutes les pages : les 5 QCM facultatifs + « Mes opportunités ».

## Règles pour chaque prompt

- Avant chaque prompt : tape `/clear`, puis **Shift+Tab** jusqu'à voir « plan mode ».
- Lis le plan avant de valider.
- Après chaque prompt : relance Streamlit (Ctrl+C puis `.venv\Scripts\python.exe -m streamlit run app/main.py`), teste, puis **commit et push** dans GitHub Desktop.
- Fais les prompts **dans l'ordre**, un seul à la fois.

---

## Prompt 1 : accueil et navigation

```
Lis @CLAUDE.md. Plan d'abord, ne code rien avant que je valide.
On réorganise le parcours de l'appli dans cet ordre : Accueil → Quiz de présentation → Quiz swipe → Mes 3 domaines → Métiers d'un domaine → Fiche métier → Établissements d'une formation. La barre latérale gauche (5 QCM facultatifs + Mes opportunités) reste visible sur toutes les pages après l'accueil.
Dans ce prompt, fais seulement :
1. La navigation entre ces écrans avec st.session_state (un écran = une fonction ou un fichier dans app/). Pour les écrans pas encore faits, mets une page « Bientôt disponible ».
2. La page d'accueil : grand titre « Chemins », une accroche courte (« Trouve ce qui te correspond, même si tu ne sais pas encore quoi faire »), une bannière d'images lue dans app/assets/ (affiche les images présentes ; s'il n'y en a pas, affiche un dégradé de couleur à la place, sans erreur), puis les 7 domaines de data/domaines.csv en grille de cartes (emoji + nom + une ligne de description), puis un gros bouton « Commencer ».
3. Crée app/assets/LISEZMOI.md : seules des images sous licence libre (Unsplash, Pexels) ou faites par l'équipe, avec la source notée dans app/assets/sources.csv (fichier, auteur, lien, licence). Aucune image chargée depuis internet pendant la démo.
Garde le thème et le style existants. Ne touche pas à engine/formations.py, scripts/ ni aux pages de Charles. Lance pytest à la fin.
```

**Ce que fait l'équipe :** quelqu'un télécharge 3 ou 4 photos d'étudiants sur unsplash.com ou pexels.com, les met dans `app/assets/` et remplit `sources.csv`.

---

## Prompt 2 : quiz de présentation sérieux

```
Lis @CLAUDE.md. Plan d'abord, ne code rien avant que je valide.
Remplace le démarrage actuel par un « Quiz de présentation », une question par écran avec barre de progression, boutons Précédent / Suivant / Passer :
1. Pseudo (facultatif, 20 caractères max, lettres/chiffres seulement, jamais de nom réel demandé).
2. Âge : liste déroulante « moins de 15 ans », 15, 16, … 25, « plus de 25 ans ».
3. Ta situation actuelle : liste à 2 niveaux lue dans data/referentiel_situations.csv (colonnes : categorie, libelle). Catégories : collège ; lycée général (2de, 1re, Tle) ; lycée technologique (1re et Tle par série : STMG, STI2D, STL, ST2S, STD2A, STHR, S2TMD, STAV) ; lycée professionnel (CAP, 2de/1re/Tle bac pro) ; études supérieures (BTS, BUT, licence L1/L2/L3, licence pro, CPGE, PASS/L.AS, école d'ingénieur, école de commerce, master, DE paramédical/social, autre formation post-bac) ; apprentissage ; en emploi ; sans activité / en recherche.
4. Diplômes déjà obtenus : choix multiples uniquement depuis data/referentiel_diplomes.csv (aucun, brevet, CAP, BEP, bac général, bac technologique + série, bac pro, DAEU, BTS, BUT, DUT, licence, licence pro, master, diplôme d'école, autre diplôme reconnu). Pas de texte libre : impossible d'écrire n'importe quoi.
5. Ce que tu cherches : première orientation / me réorienter / me spécialiser / reprendre des études / trouver une formation en alternance / je ne sais pas encore.
Crée les 2 fichiers référentiels (étiquette RÉEL, source : nomenclatures officielles du ministère, à vérifier par Axel). Garde les clés de session utilisées par Charles et par engine/affiner.py, ou adapte-les sans rien casser. Les questions sur les passions, la façon d'apprendre et les ambitions restent dans les QCM facultatifs (pas de doublon). Tests : un quiz entièrement passé ne fait pas planter. Lance pytest.
```

---

## Prompt 3 : swipe à 100 situations, arrêt quand on veut

```
Lis @CLAUDE.md. Plan d'abord, ne code rien avant que je valide.
1. Complète data/cartes.csv jusqu'à 100 situations de travail concrètes (même format : id, texte, type_riasec, domaine_exemple), environ 16 à 17 par type RIASEC, réparties sur les 7 domaines, phrases courtes à la 2e personne (« Tu répares… »). Garde les 20 cartes existantes. Mets les nouvelles cartes dans le même fichier ; Axel les relira.
2. Ordre des cartes mélangé mais équilibré (les premières cartes couvrent les 6 types).
3. Un bouton « Voir mes résultats » visible en permanence : l'élève peut arrêter après 1, 10 ou 100 cartes. Sous 10 cartes, afficher « Résultats peu fiables : réponds à quelques cartes de plus pour plus de précision » sans bloquer.
4. Compteur « 12 / 100 » et barre de progression.
5. Les résultats se recalculent à chaque fois qu'il revient au swipe puis repart.
Tests : 0 carte, 1 carte, 100 cartes ne font pas planter. Lance pytest.
```

---

## Prompt 4 : domaines → métiers → fiche métier → formations → établissements

```
Lis @CLAUDE.md et @docs/CAHIER_DES_CHARGES.md. Plan d'abord, ne code rien avant que je valide.
Crée la suite du parcours après « Mes 3 domaines » :
1. Données : crée data/metiers.csv avec les colonnes id, domaine_id, nom, phrase (une ligne), missions (3 puces séparées par ;), salaire_debut, salaire_confirme, source_salaire, insertion (texte court : « recrute », « stable », « concurrentiel »), source_insertion, evolution_techno (une phrase), formations_types (BTS;BUT;licence…), mots_cles_formations, etiquette, date_verification. Remplis seulement nom, domaine_id, phrase, missions et formations_types pour 6 à 8 métiers par domaine, étiquette HYPOTHÈSE. Laisse VIDES tous les salaires, l'insertion et leurs sources : n'invente aucun chiffre. Axel les remplira avec des sources officielles.
2. Écran « Métiers du domaine » : cartes avec nom + phrase, clic → fiche métier.
3. Écran « Fiche métier » : pas de paragraphe. Bloc de chiffres (salaire début / confirmé, insertion) avec la source et la date sous chaque chiffre, ou « Information à compléter » si vide ; 3 puces « Ce que tu fais » ; une ligne « Avec les nouvelles technologies » marquée HYPOTHÈSE ; puis la liste des formations pour y accéder.
4. Formations du métier : cherche dans data/formations.csv les formations dont le libellé contient un des mots_cles_formations (mot entier, sans accents) ou dont le type est dans formations_types. Affiche le type, le nombre d'établissements, le taux d'accès moyen (RÉEL, Parcoursup 2025). Clic → liste des établissements : nom, ville, département, taux d'accès, capacité, triés « proche d'abord » si le département est connu (QCM géographie).
5. Si formations.csv change de colonnes plus tard, centralise les noms de colonnes dans un seul endroit (constantes en haut d'un fichier engine/) pour n'avoir qu'une ligne à modifier.
Lis engine/formations.py sans le modifier ; si tu as besoin d'une fonction en plus, crée engine/metiers.py. Tests : métier sans formation, formation sans établissement, données vides. Lance pytest.
```

---

## Prompt 5 : vérifier que les QCM ont vraiment des répercussions

```
Lis @CLAUDE.md. Plan d'abord, ne code rien avant que je valide.
Je veux être sûr que chaque réponse des 5 QCM change vraiment les résultats, et pouvoir le prouver au jury.
1. Toutes les règles doivent être dans des tableaux lisibles, pas cachées dans le code :
   - data/bonus_profil.csv (cle_question, reponse, domaine_id, bonus) pour intérêts, matières, loisirs, qualités, motivations → domaines ;
   - data/regles_formations.csv (cle_question, reponse, effet, valeur) pour les effets sur les formations : filtre_distance, filtre_departement, priorite_alternance, priorite_etudes_remunerees, duree_max, priorite_encadrement…
   Montre-moi la liste complète des règles dans le plan.
2. Géographie : si l'élève donne sa commune (nouvelle question facultative du QCM 2, liste de communes, pas d'adresse) et « près de chez moi », filtrer les formations dans un rayon de 15 km (sans voiture) ou 30 km (avec voiture) grâce aux coordonnées GPS de formations.csv, si cette colonne existe. Sinon, retomber sur le département, et l'écrire à l'écran (« filtré par département, distance non disponible »).
3. Argent : si « devras travailler » = oui ou « coût » = vrai frein, mettre en avant les formations où l'alternance est possible et les études rémunérées (data/etudes_remunerees.csv : nom, type, lien_officiel, date_verification, étiqueté HYPOTHÈSE tant qu'Axel n'a pas vérifié). Ne jamais masquer les autres formations : les classer après.
4. Sous chaque domaine, métier et formation proposés, un encadré « Pourquoi on te propose ça » qui liste les règles qui ont joué (« +1 Santé : tu aimes la SVT et tu y as de bonnes notes », « affiché en premier : à 9 km de ta commune »).
5. Un mode « test » caché (case à cocher dans la barre latérale, désactivée par défaut) qui affiche le score de chaque domaine avant/après les QCM.
6. Tests pytest avec 3 profils fictifs :
   - Léa : aime et réussit la SVT, fait du bénévolat → Santé ou Social dans le top 3 ;
   - Yanis : pas de voiture, veut rester près de chez lui, commune connue → aucune formation à plus de 15 km dans les premiers résultats ;
   - Sarah : doit travailler, coût = vrai frein → formations en alternance et études rémunérées affichées en premier.
   Plus : un profil sans aucune réponse donne les mêmes résultats qu'avant (aucun effet).
Ne touche pas à engine/formations.py ni aux pages de Charles : ajoute un engine/regles.py. Lance pytest.
```

**Ce que font les autres :**
- **Charles** vérifie que `formations.csv` contient les coordonnées GPS de chaque formation. Le fichier Parcoursup a normalement une colonne de géolocalisation, mais il faut la garder. Il ajoute aussi une liste de communes avec leurs coordonnées (base officielle des codes postaux, en open data).
- **Axel** remplit `data/etudes_remunerees.csv` avec des sources officielles et vérifie `bonus_profil.csv`.
- **Attention :** le fichier Parcoursup ne contient pas les formations en apprentissage. Si on veut les afficher, Charles doit ajouter le fichier Parcoursup de l'apprentissage. Sinon, on l'écrit honnêtement à l'écran.

---

## Qui fait quoi pendant ce temps

**Axel (données, pas de code)**
- `data/metiers.csv` : salaires et insertion **uniquement avec une source officielle** (fiches métiers de France Travail, Insee, Apec, enquêtes d'insertion du ministère), avec le lien et la date. Si aucune source n'existe, il laisse la case vide.
- Il relit les 80 nouvelles cartes du swipe et `data/dispositifs.csv`.
- Il vérifie les 2 référentiels : situations et diplômes.
- Il trouve 3 ou 4 photos libres de droits pour l'accueil.

**Charles (données Parcoursup)**
- Il livre le `formations.csv` final et prévient si les noms de colonnes changent.
- Il ajoute `afficher_barre_laterale()` en haut de ses pages.
- Il passe à `criteres_filtrage(st.session_state.get("affiner", {}), st.session_state)`.

**Pablo (intégration)**
- Les prompts 1 → 4 dans l'ordre, avec un commit après chacun.
- Il fusionne vers `main` aux heures prévues.

## Ordre conseillé

- Ce soir : prompt 1, puis le prompt 2, et fusion à 20h.
- Puis : prompt 3, et fusion à 22h.
- Samedi matin : prompt 4, une fois que le `formations.csv` final et le `metiers.csv` d'Axel sont arrivés.
- Samedi après-midi : on gèle le code à 14h, puis répétition du pitch.
