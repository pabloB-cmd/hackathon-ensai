# Projet hackathon ENSAI — « Chemins » (nom provisoire)

Appli d'orientation pour toute la France : quiz de cartes à swiper → 3 domaines expliqués → explorateur des formations réelles (Parcoursup 2025, 14 252 formations) avec doubles cursus, + chemins depuis la position actuelle (terminale, L1 qui doute, réorientation). L'ENSAI n'est qu'un exemple de fiche école.
Spécification complète : docs/CAHIER_DES_CHARGES.md (la lire avant toute tâche importante). Règles de l'équipe : docs/guide-hackathon-rempli.pdf.
Équipe : Pablo (Claude Code : app, quiz, profil, chemins, intégration ; seul à merger), Charles (Claude Code : données Parcoursup, explorateur, doubles diplômes), Axel (sans Claude Code : cartes, domaines, sources, pitch). Pablo et Charles débutent en git et en Claude Code : explique brièvement.

## Règles
- Planifie d'abord : plan court, attends « vas-y » avant de coder, lancer un script, committer ou pousser.
- Réponses courtes, en français. Commandes prêtes à coller.
- Jamais de merge de PR, de `git reset --hard` ni de `push --force` sur une branche partagée.
- Aucune clé API dans le repo. Aucune API appelée pendant la démo : tout est en CSV dans data/.
- Chaque chiffre est étiqueté RÉEL (source + date), SIMULÉ ou HYPOTHÈSE. Jamais de chiffre, condition d'admission ou source inventés : sinon « information non disponible ».
- Pas de nom, prénom, adresse ni revenus demandés : pseudonyme facultatif, tout dans st.session_state.
- Ne jamais présenter le quiz comme un test psychologique ou un verdict.
- Vérifie (pytest, lancement de l'appli) avant de dire « c'est fait ». Mets à jour status/<prénom>.md à chaque push.

## Organisation
Branches : main (démo), develop (intégration), feature/<prénom>-<sujet>. PR vers develop. Mise en commun toutes les 2 h.
Propriétaires : app/main.py, pages démarrage/quiz/résultats/chemins, engine/profil.py, engine/chemins.py = Pablo ; scripts/, engine/formations.py, pages explorateur/formation/doubles diplômes, data/formations.csv = Charles ; data/cartes.csv, domaines.csv, regles_chemins.csv, ecoles_doubles_diplomes.csv, pitch/ = Axel. Ne modifie pas les fichiers d'un autre sans le dire.

## Stack
Python 3.11, Streamlit, pandas, pytest. Les gros fichiers bruts vont dans data/raw/ (ignoré par git).
Lancer : `streamlit run app/main.py` · Tests : `pytest -q`
