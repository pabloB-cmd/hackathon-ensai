"""Fiche métier : présentation courte, « Pourquoi ça pourrait te plaire » en phrases, salaires."""

from engine.redaction import LONGUEUR_PRESENTATION, pourquoi_ca_plairait, presentation_courte, salaires


def test_pourquoi_en_phrases_sans_fleche():
    texte = pourquoi_ca_plairait([
        "Tes 👍 du quiz vont vers les intérêts « Entreprenant, Conventionnel » de ce métier",
        "Maths → j'aime manier les chiffres",
        "Poste non cadre : souvent plus facile à concilier avec la vie perso (HYPOTHÈSE)",
    ])
    assert "→" not in texte and "👍" not in texte and "(HYPOTHÈSE)" not in texte
    assert texte.startswith("Dans le swipe, tu as surtout aimé des situations de type entreprenant, conventionnel")
    assert "Tu aimes maths" in texte and texte.endswith(".")
    assert pourquoi_ca_plairait([]) == ""


def test_presentation_courte_phrases_entieres():
    desc = "Première phrase assez longue pour compter. " * 20
    texte = presentation_courte(desc)
    assert 0 < len(texte) <= LONGUEUR_PRESENTATION and texte.endswith(".")


def test_salaires_debutant_sans_estimation():
    assert salaires("expert_comptable", "30 000 € – 40 000 € brut/an") == [
        ("Début de carrière", "30 000 € – 40 000 € brut/an", False)]
    assert salaires("inconnu", "") == []  # rien d'inventé
    # salaire avec de l'expérience vide : aucune ligne (pas de « à compléter »)
    assert [t for t, _, _ in salaires("expert_comptable", "30 000 €")] == ["Début de carrière"]
