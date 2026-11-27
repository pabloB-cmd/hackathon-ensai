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
