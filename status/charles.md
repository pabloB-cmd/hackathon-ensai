# Statut — Charles

Mis à jour le 27/11/2026 (branche `feature/charles-donnees`).

## Fait
- `scripts/prepare_parcoursup.py` → `data/formations.csv` : 14 252 formations (RÉEL, Parcoursup 2025, MESR), colonnes `domaines` et `double_cursus` (HYPOTHÈSE, mots-clés). Les infos établissement (public/privé, apprentissage, internat, GPS…, carte Parcoursup 2026) y sont maintenant fusionnées.
- `engine/metiers.py` : `metiers_proches(st.session_state, domaine, n=10)` — score = somme des `poids` de `liens_questionnaire_metiers.csv` (centres d'intérêt, colonnes métier, texte libre avec féminin/pluriel tolérés). Liens de poids 0 = notes (« À vérifier », « Info ») ; filtres `domaine_principal` et `ambition_duree` (≤ choix, durée vide gardée). Condition `emploi_cadre` corrigée dans le CSV : « égal à Oui » (au lieu de « non vide », qui comptait les « Non »).
- `engine/formations_proches.py` : `formations_proches(st.session_state, domaine, n=10)` — bonus aux formations des 10 premiers métiers (`formations_parcoursup`) et de leur domaine, métier cité, puis règles de `liens_questionnaire_formations.csv` : bonus, notes, « filtre souple » (zone choisie d'abord, rien d'exclu), « filtre » `ambition_duree` (exclut vraiment). Les réponses Famille n'excluent jamais.
- Si des fichiers manquent : listes vides et `message_metiers()` / `message_formations()` = « information non disponible ».
- pytest : 138 réussis, 1 en attente (bonus apprentissage, faute de données).

## Reste
- Apprentissage : le `formations.csv` du dépôt n'a encore aucun « oui » (version avec les 2 570 formations en apprentissage pas encore reçue) → bonus apprentissage non vérifiés ; le test `test_bonus_apprentissage` se lancera dès qu'elle sera là.
- Bonus « domaine de tes métiers » ramené de +1 à +0,5 (`liens_questionnaire_formations.csv`) : il remontait des formations éloignées (ex. bijoutier → ingénierie).
- Tests sur `prepare_parcoursup.py` ; pages explorateur, formation, doubles diplômes.

## Attendu des autres
- **Pablo** : nouveaux fichiers `engine/metiers.py` et `engine/formations_proches.py` (sans Streamlit) à brancher dans les pages ; afficher `message_*()` si non `None`, et `st.caption(source_metiers())`. Les clés `st.session_state` sont celles des questionnaires de main.
- **Équipe** : les poids des liens questionnaire → métiers/formations sont des HYPOTHÈSES à valider (ex. public +3 si le coût est un frein).
