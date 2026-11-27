# Cahier des charges — « Chemins » (nom provisoire)

Application d'orientation pour lycéens et étudiants, y compris en réorientation, couvrant **toutes les formations du supérieur en France**.
Hackathon ENSAI, du vendredi 27 nov. 2026 (12 h) au samedi 28 nov. 2026 (17 h). Équipe : Pablo, Axel, Charles.
Version 2 du 27/11/2026 (élargie à toute la France). Étiquettes utilisées : **RÉEL** (publié, avec source), **SIMULÉ** (créé par l'équipe), **HYPOTHÈSE** (choix de l'équipe).

---

## 1. Le problème et le public

**Problème.** Beaucoup de jeunes choisissent leurs études sans savoir ce qui leur plaît, ni quels chemins existent. Ils entrent en licence « par défaut », décrochent, ou ignorent des voies moins connues : doubles licences et doubles diplômes, prépa D2, admissions parallèles, études rémunérées. Ces informations existent, mais elles sont dispersées entre Parcoursup, Mon Master, l'ONISEP et des centaines de sites d'écoles.

**Chiffres d'accroche (RÉEL)** — Note Flash SIES n°29, « Parcours et réussite en licence : les résultats de la session 2024 », MESR, novembre 2025 :

- 49,1 % des néo-bacheliers 2023 inscrits en L1 passent en 2e année en un an ;
- 25,4 % redoublent la 1re année ;
- 10,8 % se sont réorientés hors licence à la rentrée 2024 et 14,7 % ne se sont pas réinscrits dans le supérieur, soit plus d'un sur quatre.

Source : https://www.enseignementsup-recherche.gouv.fr/sites/default/files/2025-11/nf-sies-2025-29-38293.pdf

**Public cible.**

1. Le lycéen de terminale qui ne sait pas quoi faire.
2. L'étudiant (L1 qui doute, BTS, BUT, licence, école) qui veut se réorienter, se spécialiser ou trouver un double diplôme.

**Couverture.** Toutes les formations post-bac de France présentes dans Parcoursup (14 252 formations en 2025) et, pour les étudiants, les masters de Mon Master. L'ENSAI ne sert que d'exemple de démo pour montrer une fiche école complète.

**Promesse (phrase de pitch).** « En 3 minutes, découvre des domaines qui pourraient te plaire, pourquoi, et des chemins réalistes partout en France pour y aller, y compris ceux qu'on ne t'a jamais montrés. »

**Ce que l'appli n'est pas.** Ni un test psychologique, ni un verdict, ni une confirmation d'admission ou d'éligibilité. Elle propose des pistes à explorer, avec leurs raisons, leurs sources et leurs limites.

---

## 2. Prototype vs plus tard

| Fonctionnalité | Prototype (samedi) | Plus tard |
|---|---|---|
| Démarrage rapide (3 questions, pseudonyme facultatif) | ✅ Indispensable | Compte, sauvegarde en ligne |
| Quiz de ~20 cartes à swiper | ✅ Indispensable (le cœur de la démo) | Cartes adaptatives, illustrations |
| 3 domaines proposés + explication « pourquoi » | ✅ Indispensable | Affinage par les retours des utilisateurs |
| **Explorateur national des formations** (toutes les formations Parcoursup, filtrées par domaine, type, région) | ✅ Indispensable | Ajout des formations en apprentissage |
| Fiche formation : taux d'accès, part de boursiers, type de bac des admis, ville, lien | ✅ Indispensable (données RÉELLES Parcoursup) | Insertion professionnelle |
| **Doubles licences et doubles cursus** détectés dans Parcoursup | ✅ Filtre « double cursus » | Base complète des doubles diplômes des écoles |
| Doubles diplômes des écoles (après l'entrée) | 🟡 Une fiche école d'exemple (ENSAI) + bouton « signaler un double diplôme » (maquette) | Contributions des écoles et des étudiants, avec source |
| Masters (Mon Master) pour les étudiants | 🟡 Si Axel a le temps : liste filtrable | Intégration complète |
| Chemins depuis la position actuelle | ✅ Règles générales sourcées (voir § 3.D) | Passerelles détaillées formation par formation |
| Questionnaire complémentaire | 🟡 Version courte de 5 questions, facultative | Questionnaire complet par étapes |
| Aides financières | 🟡 Page « pistes à vérifier » avec liens officiels, sans calcul | QCM d'aides détaillé |
| Témoignages | 🟡 2 ou 3 vrais témoignages avec accord, ou maquette SIMULÉ | Plateforme modérée |
| Comptes, nom et prénom, base de données | ❌ Pas pour le hackathon | Si besoin réel, avec RGPD |

**Règle de priorité :** si on manque de temps, on coupe d'abord dans le bas du tableau. Le trio « swipe → 3 domaines expliqués → formations réelles partout en France » doit marcher parfaitement.

---

## 3. Le parcours utilisateur

### A. Démarrage rapide (moins de 30 secondes, obligatoire)

1. « Où en es-tu ? » : lycée (seconde, première, terminale) / études sup (L1, L2-L3, BTS-BUT, prépa, école, master) / je veux me réorienter.
2. « Dans quelle filière ou spécialités ? » (liste + « autre », facultatif).
3. « Ce que tu cherches » : choisir une première formation / changer de voie / trouver une spécialisation ou un double diplôme.
4. Pseudonyme **facultatif**, seulement pour personnaliser l'affichage.

**Nom et prénom : non nécessaires.** Ils n'améliorent aucune recommandation et compliquent le RGPD. Tout reste dans la session du navigateur, sans compte.

### B. Quiz de cartes à swiper (2 minutes, cœur de l'appli)

- 20 cartes « situation de travail » : 👍 ça m'intéresse / 👎 pas pour moi / ⏭ je ne sais pas.
- Les cartes sont équilibrées : 3 ou 4 cartes par type d'intérêt (voir § 4).
- Résultat : **3 domaines à explorer**, chacun avec 2 ou 3 raisons tirées des cartes aimées.
- Message de limite toujours visible : « Ce sont des pistes, pas un verdict. Un quiz de 2 minutes ne mesure ni tes capacités ni ta personnalité. »

### C. Questions complémentaires (facultatives, sans bloquer)

Bouton « Affiner mes pistes (1 min) ». Une question par écran, chacune avec « passer ». Ces 5 réponses changent **vraiment** les formations proposées :

1. « Tu as besoin de gagner de l'argent rapidement ? » → met en avant les formations courtes (BTS, BUT), l'alternance et les études rémunérées.
2. « Dans quelle(s) région(s) es-tu prêt à étudier ? » → filtre par région (jamais d'adresse).
3. « Tu préfères apprendre par la pratique ou par la théorie ? » → BTS/BUT/écoles ou licence/CPGE.
4. « Combien d'années d'études envisages-tu ? » (2 / 3 / 5 / plus).
5. « Les concours ou la fonction publique t'intéressent ? »

### D. Explorer un domaine : formations réelles partout en France

- 3 à 5 métiers par domaine (lien vers la fiche ONISEP).
- **Toutes les formations Parcoursup du domaine**, filtrables par type (licence, BUT, BTS, CPGE, école d'ingénieurs, école de commerce…), région, « double cursus », sélectivité.
- Chaque formation affiche les données RÉELLES Parcoursup 2025 : capacité, nombre de vœux, taux d'accès, part de boursiers parmi les admis, répartition des admis par type de bac, ville, lien. Avec la mention « Parcoursup 2025 ».
- Message honnête : « Le taux d'accès est un indicateur global de la formation, pas ta chance personnelle d'être admis. »
- **Chemins depuis ta position** : des règles générales, chacune avec sa source officielle. Par exemple : en L1, on peut refaire des vœux sur Parcoursup pour se réorienter ; après un Bac+2 ou Bac+3, beaucoup d'écoles proposent une admission sur titres. Ces règles s'affichent selon la situation, sans inventer de conditions propres à une formation.

### E. Doubles diplômes et doubles cursus

- **Avant l'entrée (lycéens)** : filtre « double cursus » sur les formations Parcoursup dont le libellé indique une double licence, un bicursus ou un double diplôme. Étiquette : « détecté à partir du libellé Parcoursup, à vérifier sur la fiche de la formation ».
- **Après l'entrée (étudiants)** : il n'existe pas de base nationale des doubles diplômes entre écoles. Pour la démo, une **fiche école d'exemple (ENSAI)** montre ce que l'appli afficherait pour chaque école, avec ses vrais doubles diplômes sourcés. À côté, un bouton « Signaler un double diplôme (avec lien officiel) » montre comment on compléterait la base pour toutes les écoles (maquette).
- Phrase pour le jury : « Les doubles cursus post-bac viennent des données nationales. Pour les doubles diplômes entre écoles, aucune base nationale n'existe : c'est exactement le manque qu'on veut combler, et voici comment. »

### F. Pages secondaires

- **Aides à vérifier :** pistes (bourse sur critères sociaux, logement, mobilité, alternance) avec liens officiels et la phrase « Vérifie ton éligibilité sur le site officiel ». Aucune question sur les revenus ni la famille.
- **Témoignages :** 2 ou 3 récits réels (avec accord écrit) ou une maquette clairement étiquetée SIMULÉ.

---

## 4. Données et sources

### Stratégie (réaliste en 29 h)

On ne saisit **rien école par école**. On s'appuie sur des jeux de données nationaux, téléchargés une fois et réduits à quelques colonnes. L'appli lit ensuite un petit fichier local (pas d'API pendant la démo).

| Donnée | Source | Couverture | Usage |
|---|---|---|---|
| **Formations post-bac** | Parcoursup open data, session 2025 (MESR) : https://data.enseignementsup-recherche.gouv.fr/explore/dataset/fr-esr-parcoursup — Licence Ouverte | 14 252 formations, hors apprentissage | Cœur de l'explorateur national |
| Masters | Mon Master open data (MESR) : https://data.enseignementsup-recherche.gouv.fr/explore/dataset/fr-esr-mon_master | Masters en France | Pour les étudiants (si le temps le permet) |
| Fiches métiers | ONISEP, Idéo-Fiches métiers : https://www.data.gouv.fr/datasets/ideo-fiches-metiers — ODbL | Métiers référencés ONISEP | Métiers par domaine |
| Domaines | ONISEP, Idéo-Nomenclature domaines et sous-domaines : https://www.data.gouv.fr/datasets/ideo-nomenclature-onisep-domaines-et-sous-domaines | Nomenclature nationale | Classer formations et métiers |
| Fiches formations (plus tard) | ONISEP, Idéo-Fiches formations (XML, ODbL) : https://www.data.gouv.fr/datasets/ideo-fiches-formations | Formation initiale liée à un métier | Descriptions détaillées |
| Modèle d'intérêts (RIASEC) | J. L. Holland, *Making Vocational Choices*, 3e éd., 1997 ; O*NET Interest Profiler : https://www.onetcenter.org/dl_files/IP_Manual.pdf | — | Classer les cartes et les domaines |
| Réussite en licence | Note Flash SIES n°29, nov. 2025 (lien § 1) | — | Accroche du pitch |
| Exemple d'école : ENSAI | https://ensai.fr/en/2-cursus/cursus-ingenieur-2/ et https://ensai.fr/en/international-double-degrees/ (lues le 27/11/2026) | 1 école | Fiche école d'exemple |

### Colonnes Parcoursup 2025 à garder (noms exacts de la documentation officielle)

`LIB_FOR_VOE_INS`, `form_lib_voe_acc`, `fil_lib_voe_acc`, `detail_forma` (libellés), `G_EA_LIB_VX` (établissement), `cod_uai`, `ville_etab`, `dep_lib`, `region_etab_aff`, `acad_mies`, `Fili` (type : licence, LAS, PASS, BUT, BTS, CPGE, IFSI, école d'ingénieurs, école de commerce, EFTS, autres), `capa_fin` (capacité), `voe_tot` (vœux), `Taux_acces_ens` (taux d'accès), `pct_bours` (% d'admis néo-bacheliers boursiers), `pct_BG`, `pct_BT`, `pct_BP` (% d'admis par type de bac).

Méthodologie officielle : https://data.enseignementsup-recherche.gouv.fr/api/datasets/1.0/fr-esr-parcoursup/attachments/methodologie_opendata_2025pdf

### Comment relier formations et domaines (étape clé, Charles + Axel)

Parcoursup n'a pas de champ « domaine ». On crée `data/mots_cles_domaines.csv` : pour chaque domaine de l'appli, une liste de mots-clés cherchés dans les libellés (ex. « statistique », « mathématiques », « économie », « data » → domaine « données et chiffres »). Étiquette HYPOTHÈSE, et chaque formation garde son libellé officiel pour qu'on puisse vérifier.
Même méthode pour le filtre « double cursus » : mots-clés « double licence », « double diplôme », « bicursus », « double cursus », « bi-licence ».

### Limites à assumer devant le jury

- Parcoursup ne contient pas les formations **en apprentissage** : on le dit, c'est l'étape suivante.
- Le taux d'accès est un indicateur de la formation, pas une probabilité personnelle.
- La détection par mots-clés peut se tromper : chaque formation garde son libellé officiel et son lien.
- Les données ONISEP sont sous licence ODbL : citer la source et partager la base dérivée sous la même licence.

### Formats de fichiers (le contrat entre vous, dans `data/`)

```
formations.csv          extrait Parcoursup 2025 (colonnes ci-dessus) + colonnes ajoutées : domaines, double_cursus (oui/non)
mots_cles_domaines.csv  domaine, mots_cles (séparés par ;), etiquette
cartes.csv              id, texte, type_riasec (R/I/A/S/E/C), domaine_exemple
domaines.csv            id, nom, codes_riasec (ex. "IC"), description, metiers (séparés par ;), source_url, date_info
regles_chemins.csv      situation, chemin, explication, source_url, date_info
ecoles_doubles_diplomes.csv  ecole, partenaire, annee, conditions_texte_source, source_url, date_info
temoignages.csv         prenom_ou_pseudo, parcours, texte, accord (oui/non), etiquette
```

Règle : si une case est inconnue, on la laisse vide et l'appli affiche « information non disponible ». On n'invente jamais.

**Comment Charles récupère Parcoursup :** sur la page du jeu de données, onglet « Export », télécharger le CSV complet, puis un petit script `scripts/prepare_parcoursup.py` garde les colonnes utiles et ajoute `domaines` et `double_cursus`. Le fichier final (quelques Mo) est mis dans `data/`.

---

## 5. Risques et parades

| Risque | Parade |
|---|---|
| Le jury dit « c'est un test d'orientation de plus » | 3 différences : swipe de situations concrètes ; explication transparente des pistes ; formations réelles de toute la France avec leurs vrais chiffres, y compris doubles cursus. |
| « Et les doubles diplômes des écoles ? » | Aucune base nationale n'existe : la fiche ENSAI montre le résultat visé, le bouton « signaler » montre comment le compléter. |
| Mots-clés qui classent mal une formation | Libellé officiel toujours affiché ; Axel vérifie un échantillon par domaine. |
| Faire croire à une évaluation psychologique | Message de limite visible ; vocabulaire « pistes », jamais « ton profil est… ». |
| Données personnelles | Pas de nom ni de compte ; tout reste dans la session ; région seulement, jamais d'adresse ni de revenus. |
| Aides : laisser croire à une éligibilité | Aucun calcul ; seulement « pistes à vérifier » avec lien officiel. |
| Témoignages : consentement | Accord écrit ; sinon maquette SIMULÉ ; jamais un nom réel sur un faux témoignage. |
| Fichier Parcoursup lourd ou lent | Réduit aux colonnes utiles une fois pour toutes ; mise en cache dans l'appli. |
| Démo qui plante (réseau) | Tout est local dans le repo ; test en mode avion samedi matin ; captures d'écran en plan B. |
| Quota Claude Pro épuisé | Deux comptes Pro (Pablo, Charles) ; Claude Code réservé au code ; `/clear` entre les tâches. |

---

## 6. Plan de travail

Pablo et Charles ont Claude Pro (Claude Code), Axel n'en a pas : Axel prend tout ce qui demande de la recherche, de la vérification et de l'écriture (il peut utiliser la version gratuite d'un assistant IA dans son navigateur).

| Moment | Pablo (Claude Code) | Charles (Claude Code) | Axel (contenu, sources, pitch) |
|---|---|---|---|
| Ven. 14 h 30 → 16 h | Squelette Streamlit : démarrage rapide + swipe avec 6 cartes factices + écran résultat | Télécharger Parcoursup 2025 ; `scripts/prepare_parcoursup.py` (colonnes utiles) | Choisir 6 à 8 domaines avec l'équipe ; écrire les 20 cartes (`cartes.csv`) |
| Ven. 16 h (point) | Fusion des branches, test ensemble | Premier `formations.csv` réduit | `cartes.csv` v1 |
| Ven. 16 h → 18 h | Calcul du profil + 3 domaines + explications | `mots_cles_domaines.csv` (avec Axel) + colonnes `domaines` et `double_cursus` | `domaines.csv` (description, métiers ONISEP) ; vérifier un échantillon de formations par domaine |
| Ven. 18 h (point) | Fusion, test | | |
| Ven. 18 h → 20 h | Page « chemins » depuis la position + questions complémentaires | Explorateur national : `engine/formations.py` + page liste filtrable + fiche formation | `regles_chemins.csv` (règles générales sourcées) ; 3 personas SIMULÉS |
| Ven. 20 h → 22 h | Intégration ; v1 complète sur `develop` | Page doubles diplômes (filtre double cursus + fiche ENSAI + maquette « signaler ») | `ecoles_doubles_diplomes.csv` (ENSAI) ; page aides (liens officiels) ; 2 ou 3 témoignages réels avec accord |
| Ven. 22 h | Dernier point, `develop` stable, dodo | | |
| Sam. 9 h → 12 h | Polish visuel, corrections, tests | Mon Master si le temps le permet ; tests sur les données | Slides, script du pitch, minutage |
| Sam. 12 h → 14 h | Gel du code ; `develop` → `main` ; test en mode avion | Captures d'écran plan B | Répétition du pitch à trois |
| Sam. 14 h → 15 h | Soumission (2 h de marge) | | |

Points de mise en commun : 16 h, 18 h, 20 h, 22 h, puis samedi 11 h et 13 h. Chacun pousse sa branche, ouvre une pull request vers `develop`, Pablo fusionne, on lance l'appli ensemble.

**Règle avec deux Claude Code :** Pablo touche `app/main.py`, `app/pages/` (démarrage, quiz, résultats, chemins) et `engine/profil.py`, `engine/chemins.py` ; Charles touche `scripts/`, `engine/formations.py`, `app/pages/` (explorateur, fiche formation, doubles diplômes) et `data/formations.csv`. Jamais les mêmes fichiers en même temps. Quotas : chacun regarde `/usage` à chaque point.

**Stack.** Python 3.11, Streamlit, pandas, pytest. Données en CSV dans `data/`. Aucune API externe pendant la démo.

**Structure du repo.**

```
app/main.py                  point d'entrée Streamlit
app/pages/                   écrans (démarrage, quiz, résultats, explorateur, fiche formation, doubles diplômes, aides, témoignages)
engine/profil.py             calcul du profil RIASEC et des 3 domaines + explications
engine/formations.py         chargement, filtres, recherche dans formations.csv
engine/chemins.py            règles de chemins selon la situation
scripts/prepare_parcoursup.py  préparation des données (lancé une fois par Axel)
data/*.csv                   données (contrat § 4)
tests/                       tests pytest
docs/                        guide, cahier des charges
status/<prénom>.md           statut de chacun
```

**Calcul du profil (simple et explicable).** Pour chaque type RIASEC : score = (nb de 👍) / (nb de cartes montrées de ce type), sans compter les ⏭. Score d'un domaine = somme des scores des types de son code (le 1er type compte double). On garde les 3 meilleurs domaines, et pour chacun on cite les cartes aimées qui y contribuent.

**Comment présenter le modèle de Holland (honnêtement).** C'est un modèle d'**intérêts** professionnels très utilisé en orientation ; il ne mesure ni les aptitudes ni la personnalité. Les questionnaires validés (comme l'O*NET Interest Profiler) comptent des dizaines de questions testées statistiquement. **Nos 20 cartes ne sont pas un test validé** (étiquette HYPOTHÈSE). Limites : les intérêts évoluent, les stéréotypes (genre, milieu) influencent les réponses, les cartes reflètent les choix de l'équipe. Phrase pour le jury : « On s'appuie sur un cadre reconnu pour structurer les cartes, sans prétendre faire un test. Chaque piste montre pourquoi elle apparaît. »
