from engine.demarrage import (
    AUTRE, LYCEE_GENERAL, LYCEE_PRO, LYCEE_TECHNO, OBJECTIFS, SITUATION_AUTRE, SITUATIONS,
    SPECIALITES, SUP, categorie, demande_specialites, demande_specialites_terminale,
    valider_specialites,
)


def test_situations_ont_une_categorie_valide():
    assert set(SITUATIONS.values()) <= {LYCEE_GENERAL, LYCEE_TECHNO, LYCEE_PRO, SUP, AUTRE}
    assert SITUATION_AUTRE in SITUATIONS


def test_exemples_de_la_demande_presents():
    for libelle in ["Terminale générale", "Terminale technologique — STMG", "Terminale professionnelle",
                    "L1 — Droit", "L1 — PASS", "L1 — LAS", "L2 — Économie-gestion", "BTS", "BUT",
                    "École d'ingénieurs", "École de commerce", "Master"]:
        assert libelle in SITUATIONS, libelle


def test_categories():
    assert categorie("Terminale technologique — STMG") == LYCEE_TECHNO
    assert categorie("Terminale professionnelle") == LYCEE_PRO
    assert categorie("L1 — Droit") == SUP
    assert categorie("inconnu") == AUTRE


def test_specialites_officielles():
    assert len(SPECIALITES) == 13
    assert len(set(SPECIALITES)) == 13
    assert len(OBJECTIFS) == 4


def test_qui_voit_les_specialites():
    assert demande_specialites("Terminale générale")
    assert demande_specialites("Première générale")
    assert not demande_specialites("Terminale technologique — STMG")
    assert demande_specialites_terminale("Terminale générale")
    assert not demande_specialites_terminale("Première générale")


def test_valider_specialites():
    a, b, c, d = SPECIALITES[:4]
    assert valider_specialites([a, b, c], [a, b]) == []
    assert valider_specialites([a, b, c]) == []
    assert valider_specialites([]) == []
    assert valider_specialites([a, b, c, d])            # plus de 3 en 1re
    assert valider_specialites([a, b, c], [a])          # 1 seule en terminale
    assert valider_specialites([a, b, c], [a, d])       # d pas en 1re
