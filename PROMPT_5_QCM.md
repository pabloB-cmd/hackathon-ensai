# Prompt des 5 QCM facultatifs (tel qu'envoyé à Claude Code le 27/11 vers 18h50)

> **Important :** ce texte, c'est ce qu'on a *demandé*. La vérité, c'est le code : `engine/questionnaires/` (un fichier par QCM, avec les clés), `engine/opportunites.py`, `app/questionnaire.py`, `app/opportunites.py`, `app/barre_laterale.py`, `data/bonus_profil.csv`, `data/dispositifs.csv`. En cas de doute, c'est le code qui fait foi.

## En-tête ajouté par Pablo

Lis @CLAUDE.md et @docs/CAHIER_DES_CHARGES.md. Plan d'abord. Remplis les 5 pages « Bientôt disponible » de la barre latérale avec les questionnaires ci-dessous. Changement : pas de page « Mon profil » avec 5 cartes, c'est la barre latérale qui sert de menu, avec les statuts. Si engine/affiner.py fait déjà une partie de ça, réutilise-le sans casser criteres_filtrage. Garde la mise en forme existante.

## ORGANISATION
- Une question par écran, barre de progression, boutons « Précédent », « Passer » et « Terminer plus tard ».
- Toutes les questions sont facultatives : si une réponse manque, l'appli marche quand même (pas de filtre, pas d'erreur).
- Sous chaque question, une phrase « Pourquoi on te demande ça ».
- À la fin de chaque questionnaire, un résumé de 2-3 lignes : « Ce qu'on retient de toi » + ce que ça change dans les résultats.
- Ne demande jamais : nom, adresse exacte, revenus en euros, détails sur la famille au-delà des questions ci-dessous.
- Stocke chaque réponse dans st.session_state avec les clés indiquées (l'explorateur de Charles les utilise, ne les renomme pas).

## QCM 1 — INTÉRÊTS ET PASSIONS
- interets_matieres_aimees : matières aimées (maths, français, histoire-géo, SES, SVT, physique-chimie, philo, langues, informatique/NSI, arts, musique, EPS, autre)
- interets_matieres_reussies : même liste
- interets_loisirs : sport, musique, jeux vidéo, dessin, lecture, écriture, informatique/programmation, cuisine, photo/vidéo, bricolage, mode, nature/animaux, autre
- interets_activites : club sportif, association, bénévolat, délégué de classe, job, conservatoire, compétitions, aucune
- interets_sujets : texte libre court
- interets_progres : texte libre court
Usage : bonus aux domaines + raisons affichées. Matière aimée ET réussie compte plus.

## QCM 2 — ENVIRONNEMENT GÉOGRAPHIQUE
- geo_departement : liste déroulante
- geo_type_lieu : grande ville / ville moyenne / petite ville / campagne
- geo_transports : à pied/vélo, bus/tram/métro, train, voiture, peu de transports disponibles
- geo_temps_trajet_max : moins de 30 min / jusqu'à 1 h / plus d'1 h
- geo_infrastructures : université, IUT, lycée avec BTS ou prépa, CFA, bibliothèque, espace calme, je ne sais pas
- geo_mobilite : près de chez moi / mon département / ma région / partout en France / à l'étranger
- geo_logement : oui / oui avec une aide / non / je ne sais pas
Usage : tri « proche d'abord », puis « plus loin mais envisageable avec un logement étudiant ».

## QCM 3 — RESSOURCES ET CONTRAINTES FAMILIALES
- famille_cout : pas un problème / à surveiller / un vrai frein / je ne sais pas
- famille_boursier : oui / non / je ne sais pas
- famille_travailler : oui / peut-être / non
- famille_etudes_sup : oui / non / je ne sais pas
- famille_aide_demarches : oui / un peu / non
- famille_equipement : oui chez moi / seulement au lycée ou en bibliothèque / difficilement
- famille_prioritaire : oui / non / je ne sais pas
Usage : déclenche des pistes (bourses, logement, alternance, mentorat, accompagnement, prêt d'ordinateur). Ton bienveillant.

## QCM 4 — PERSONNALITÉ ET FAÇON D'APPRENDRE
- perso_pratique_theorie : concret / théorie / mélange
- perso_encadrement : très encadré / autonome / ça dépend
- perso_seul_groupe : seul / en groupe / les deux
- perso_social : à l'aise / réservé au début / timide
- perso_rythme : peu de temps / normal / beaucoup de temps
- perso_organisation : très organisé / ça dépend / j'ai du mal
- perso_travail : jusqu'à y arriver / demande de l'aide / laisse tomber
- perso_qualites (max 3) : curieux, créatif, persévérant, rigoureux, à l'écoute, leader, manuel, sportif
Usage : pratique → BUT, BTS, alternance ; théorie → licence, prépa ; encadrement → BTS, BUT, prépa ; autonomie → université. Pas un test psychologique.

## QCM 5 — AMBITIONS ET OBJECTIFS
- ambition_metiers : texte libre + « pas encore d'idée »
- ambition_duree : 2 ans / 3 ans / 5 ans / plus / je ne sais pas
- ambition_moteur : aider les autres, créer, entreprendre, voyager, comprendre le monde, bien gagner ma vie, être utile à la société, la stabilité
- ambition_court_terme : texte libre court
- ambition_long_terme : texte libre court
- ambition_inquietude : mon niveau, le coût, partir loin, me tromper de voie, ne pas savoir quoi faire, manquer de confiance, rien de particulier
Usage : filtre la durée, recherche les métiers cités dans les libellés de formations, alimente « Mes opportunités ».

## ÉCRAN « MES OPPORTUNITÉS »
- Lit data/dispositifs.csv (nom, type, pour_qui, description_courte, lien_officiel, date_verification, condition_declenchement).
- 3 blocs : Aides financières, Accompagnement, Découvrir avant de choisir. Chaque piste : « parce que tu as dit… », lien officiel, date, « À vérifier ».
- Jamais « tu as droit à ». Aucun montant, condition ni lien inventé.

## Ce que le code fait en plus (d'après Claude Code)
- `criteres_filtrage(st.session_state.get("affiner", {}), st.session_state)` renvoie : région, département, mobilité, logement possible, durée max, types de formation conseillés, métiers cités. La région est écrite comme dans Parcoursup (ex. « Ile-de-France », sans accent).
