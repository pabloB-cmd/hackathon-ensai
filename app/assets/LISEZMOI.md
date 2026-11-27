# Images de l'appli (app/assets/)

La bannière de la page d'accueil affiche les images de ce dossier (`.jpg`, `.jpeg`, `.png`, `.webp`, triées par nom, 4 au maximum). S'il n'y en a aucune, l'appli affiche un dégradé de couleur à la place.

## Règles

- **Seulement** des images sous licence libre (Unsplash, Pexels) ou faites par l'équipe.
- **Chaque image** a sa ligne dans `sources.csv` : `fichier,auteur,lien,licence`.
  - Exemple : `banniere_1.jpg,Jane Doe,https://unsplash.com/photos/xxxx,Licence Unsplash`
  - Image de l'équipe : `banniere_2.png,Équipe Chemins,,Créée par l'équipe`
- **Aucune image chargée depuis internet pendant la démo** : on télécharge le fichier ici, on ne met jamais d'URL dans le code.
- Pas de photo où l'on reconnaît une personne sans son accord, pas de logo d'école ou de marque.
- Fichiers légers (moins de 500 Ko si possible), format paysage, noms sans espaces ni accents.
