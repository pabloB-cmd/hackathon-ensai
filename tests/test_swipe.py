"""Carte à swiper du quiz (app/swipe.py) : enregistrement des réponses, sans Streamlit."""

from app.swipe import CHOIX_SWIPE, SEUIL, enregistrer_reponse, reponse_du_swipe
from engine.profil import NON, OUI, PASSE


def test_memes_valeurs_qu_avant():
    assert (OUI, NON, PASSE) == ("oui", "non", "passe")
    assert CHOIX_SWIPE == {"oui", "non"}  # le swipe n'a que 2 sens
    assert 0.25 <= SEUIL <= 0.35  # environ 30 % de la largeur


def test_enregistrer_reponse():
    reponses = {}
    assert enregistrer_reponse(reponses, "12", OUI)
    assert enregistrer_reponse(reponses, "13", NON)
    assert enregistrer_reponse(reponses, "14", PASSE)
    assert reponses == {"12": "oui", "13": "non", "14": "passe"}


def test_enregistrer_reponse_refuse_double_et_invalide():
    reponses = {"12": "oui"}
    assert not enregistrer_reponse(reponses, "12", NON)  # déjà répondue : pas d'écrasement
    assert not enregistrer_reponse(reponses, "13", "peut-être")
    assert not enregistrer_reponse(reponses, None, OUI)
    assert not enregistrer_reponse(reponses, "", OUI)
    assert reponses == {"12": "oui"}


def test_reponse_du_swipe_ne_garde_que_la_carte_affichee():
    assert reponse_du_swipe({"id": "7", "choix": "oui"}, "7") == "oui"
    assert reponse_du_swipe({"id": "7", "choix": "non"}, 7) == "non"  # identifiant texte ou nombre
    assert reponse_du_swipe({"id": "6", "choix": "oui"}, "7") is None  # ancien message
    assert reponse_du_swipe({"id": "7", "choix": "passe"}, "7") is None  # pas de swipe « passe »
    assert reponse_du_swipe({"id": "7"}, "7") is None
    assert reponse_du_swipe(None, "7") is None
    assert reponse_du_swipe("oui", "7") is None
