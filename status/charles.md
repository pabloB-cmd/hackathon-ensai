# Statut — Charles

Mis à jour le 27/11/2026 (branche `feature/charles-donnees`).

## Fait
- `scripts/prepare_parcoursup.py` → `data/formations.csv` : 14 252 formations (RÉEL, Parcoursup 2025, MESR), colonnes `domaines` et `double_cursus` (HYPOTHÈSE, mots-clés). Les infos établissement (public/privé, apprentissage, internat, GPS…, carte Parcoursup 2026) y sont maintenant fusionnées.
- `engine/metiers.py` : `metiers_proches(st.session_state, domaine, n=10)` — métiers Onisep classés par centres d'intérêt touchés, avec raisons (« tu aimes : Dessin → j'aime dessiner »), filtres `domaine_principal` et `ambition_duree` (≤ choix ; durée vide gardée). Comparaison tolérante des choix (`normaliser_choix` : minuscules, accents, « / », écriture inclusive). `source_metiers()`.
- `engine/formations_proches.py` : `formations_proches(st.session_state, domaine, n=10)` — formations Parcoursup classées par centres d'intérêt, puis métier cité (`ambition_metiers` → colonne `formations_parcoursup` de `metiers_onisep.csv`), puis proximité et règles (`regles_questionnaires.csv` : bonus ou note, jamais d'exclusion).
- Si des fichiers manquent : listes vides et `message_metiers()` / `message_formations()` = « information non disponible » (pas de plantage).
- pytest : 43 réussis, 11 en attente (voir ci-dessous).

## Reste
- Les liens questionnaire → métiers/formations sont « à refaire » (LISEZMOI) : `reponses_vers_centres.csv`, `liens_metier_centre.csv`, `liens_centre_parcoursup.csv`, `regles_questionnaires.csv` sont absents de `data/`. Tant qu'ils manquent, les deux classements renvoient « information non disponible » et 11 tests sont en attente (ils se réactivent seuls quand les fichiers reviennent).
- Apprentissage : aucune formation de `formations.csv` n'est en apprentissage (l'open data Parcoursup 2025 l'exclut) → le bonus `famille_travailler` ne se déclenche pas.
- Règles non appliquées : distance (`geo_temps_trajet_max`, pas de position de l'élève), `famille_boursier` (seuil « valeur élevée » non défini).
- Tests sur `prepare_parcoursup.py` ; pages explorateur, formation, doubles diplômes.

## Attendu des autres
- **Pablo** : nouveaux fichiers `engine/metiers.py` et `engine/formations_proches.py` (sans Streamlit) à brancher dans les pages ; afficher `message_*()` si non `None`, et `st.caption(source_metiers())`. Les clés `st.session_state` sont celles des questionnaires de main.
- **Axel / équipe** : refaire les liens questionnaire → métiers/formations (fichiers ci-dessus). `formations.csv` de main a été remplacé par un fichier de 81 lignes (commit `b38ab7a`) : à régler ensemble avant le merge.
