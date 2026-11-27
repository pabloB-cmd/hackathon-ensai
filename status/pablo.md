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
