# Projet hackathon ENSAI — Radar des droits (nom provisoire)

Thème : un outil utile pour 269 millions d'étudiants.
Équipe : Pablo (intégration, app, moteur ; merge les PR), Axel (règles, données, tests), Charles (contenu, personas, pitch).
Guide complet des règles : docs/guide-hackathon-rempli.pdf — la section 2 prime sur tes habitudes.

## Règles de travail
- Planifie d'abord : propose un plan court, attends « vas-y » avant de coder, lancer un script ou pousser.
- Réponses courtes, en français. Commandes prêtes à coller, `gh` de préférence.
- Ne merge jamais une PR, jamais de `git reset --hard` ni de `push --force` sur une branche partagée.
- Jamais de clé API dans le chat ou le repo (variables d'environnement ou `.env` ignoré).
- À chaque push, mets à jour `status/<prénom>.md` (fait / reste / attendu des autres).
- Vérifie (tests, lancement de l'app) avant de dire « c'est fait » ; sinon dis ce qui n'est pas vérifié.
- Chaque chiffre est étiqueté RÉEL (avec source), SIMULÉ ou HYPOTHÈSE. Aucun chiffre ni source inventés.
- Démo hors ligne : aucune API appelée pendant la démo, résultats figés dans le repo.

## Organisation
- Branches : `main` (démo stable), `develop` (intégration), `feature/<prénom>-<sujet>`. PR vers `develop`.
- Propriétaires : `app/`, `engine/`, `ROADMAP.md` = Pablo ; `rules/`, `data/`, `tests/` = Axel ; `content/`, `personas/`, `pitch/` = Charles.
  Ne modifie le fichier d'un autre que pour un petit changement signalé dans la PR.
- Mise en commun toutes les 2 h.

## Stack
Python 3.11, Streamlit, pandas, pytest. Règles dans `rules/<pays>/*.yaml`.
Lancer : `streamlit run app/main.py` · Tests : `pytest -q`

## Contrat (détail dans ROADMAP.md)
Règle : {id, nom, pays, conditions, montant, echeance, pieces, source_url, etiquette}
Moteur : `evaluer(profil: dict) -> list[Resultat]`
