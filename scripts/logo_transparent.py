"""Crée app/static/logo_transparent.png et app/static/logo_sombre.png à partir de app/static/logo.png.

Fond blanc → transparent sans halo : chaque pixel est vu comme un mélange « couleur du logo + blanc » ;
on retrouve la couleur d'origine la plus proche (indigo, lavande, bleu nuit) et la part de blanc devient de
la transparence. Version sombre : le bleu nuit (« Cap », slogan) devient gris clair. Lancer :
python scripts/logo_transparent.py
"""

from pathlib import Path

import numpy as np
from PIL import Image

DOSSIER = Path(__file__).resolve().parent.parent / "app" / "static"
COULEURS = np.array([[79, 70, 229], [199, 210, 254], [30, 27, 75]], dtype=float)  # indigo, lavande, bleu nuit
BLEU_NUIT = 2
GRIS_CLAIR = np.array([226, 232, 240], dtype=float)


def detourer(image: Image.Image, sombre: bool = False) -> Image.Image:
    p = np.asarray(image.convert("RGB"), dtype=float)
    blanc = 255.0
    meilleurs_t = np.zeros(p.shape[:2])
    meilleur_k = np.zeros(p.shape[:2], dtype=int)
    meilleure_erreur = np.full(p.shape[:2], np.inf)
    for k, c in enumerate(COULEURS):
        # p = t·c + (1 − t)·blanc  →  t estimé par moindres carrés sur les 3 canaux
        ecart = blanc - c
        t = np.clip(((blanc - p) * ecart).sum(-1) / (ecart ** 2).sum(), 0, 1)
        erreur = ((blanc - t[..., None] * ecart - p) ** 2).sum(-1)
        mieux = erreur < meilleure_erreur
        meilleure_erreur[mieux], meilleurs_t[mieux], meilleur_k[mieux] = erreur[mieux], t[mieux], k
    rgb = COULEURS[meilleur_k]
    if sombre:
        rgb[meilleur_k == BLEU_NUIT] = GRIS_CLAIR
    alpha = np.where(meilleurs_t < 0.02, 0, meilleurs_t)  # blanc presque pur → totalement transparent
    rgba = np.dstack([rgb, alpha * 255]).round().clip(0, 255).astype(np.uint8)
    return Image.fromarray(rgba, "RGBA")


def main():
    origine = Image.open(DOSSIER / "logo.png")
    detourer(origine).save(DOSSIER / "logo_transparent.png", optimize=True)
    detourer(origine, sombre=True).save(DOSSIER / "logo_sombre.png", optimize=True)
    print("logo_transparent.png et logo_sombre.png créés")


if __name__ == "__main__":
    main()
