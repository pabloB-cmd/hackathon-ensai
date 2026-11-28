# Polices locales (démo hors ligne) — thème « cahier d'école »

- `caveat.woff2` : Caveat (The Caveat Project Authors), écriture manuscrite, **titres seulement**.
  Variable (poids 400 à 700), sous-ensemble latin. Paquet npm `@fontsource-variable/caveat@5.3.0`.
  Licence : `OFL-caveat.txt`.
- `atkinson-hyperlegible-400.woff2`, `-700.woff2`, `-400-italic.woff2` : Atkinson Hyperlegible (Braille
  Institute of America), conçue pour la lisibilité, **texte courant**. Sous-ensemble latin. Paquet npm
  `@fontsource/atkinson-hyperlegible@5.3.0`. Licence : `OFL-atkinson-hyperlegible.txt`.
- `lora.woff2` : Lora (The Lora Project Authors), serif classique, **titres des questions** du questionnaire.
  Variable (poids 400 à 700), sous-ensemble latin. Paquet npm `@fontsource-variable/lora@5.3.0`.
  Licence : `OFL-lora.txt` (nom de police réservé « Lora » : fichier non modifié).

Le sous-ensemble latin couvre le français (é, œ, « », ’, €). Les trois polices sont sous SIL Open Font
License 1.1 : texte complet dans les fichiers OFL-*.txt, copiés depuis github.com/google/fonts (ofl/).
Elles sont servies par Streamlit (`server.enableStaticServing`, déclarées dans `.streamlit/config.toml`),
donc aucun appel réseau pendant la démo.
