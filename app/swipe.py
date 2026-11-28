"""Carte à swiper du quiz « Cette situation, ça te parle ? » — propriétaire : Charles.

Composant maison (st.components.v2, HTML/CSS/JS inline, aucune ressource externe) :
- la carte suit le doigt ou la souris (événements « pointer ») et penche ; bandeau vert « J'aime 👍 »
  vers la droite, rouge « Pas pour moi 👎 » vers la gauche ;
- au-delà de SEUIL (30 % de la largeur), la carte sort de l'écran et renvoie {id, choix} à Python ;
  en dessous, elle revient au centre ;
- flèches ← / → du clavier : même chose.
Secours : la carte Streamlit classique (texte) reste dans la page ; la CSS la masque seulement quand le
composant a confirmé son chargement (attribut data-swipe-pret sur <body>). Les boutons 👎 / 👍 /
« Je ne sais pas » marchent toujours.
Enregistrement identique à avant : st.session_state["reponses"][id_carte] = "oui" / "non" / "passe".
"""

import streamlit as st

from engine.profil import NON, OUI, PASSE

SEUIL = 0.30  # part de la largeur de la carte à dépasser pour valider un swipe
CHOIX_SWIPE = {OUI, NON}  # le swipe n'a que 2 sens ; « passe » passe par son bouton
CHOIX_VALIDES = {OUI, NON, PASSE}


def enregistrer_reponse(reponses: dict, id_carte, choix) -> bool:
    """Enregistre la réponse à la carte courante. Renvoie True si elle a été enregistrée.

    Refusé : choix inconnu, carte sans identifiant, ou carte déjà répondue (double envoi
    d'un swipe suivi d'un clic, ancien message du composant…).
    """
    if id_carte is None or str(id_carte) == "" or choix not in CHOIX_VALIDES or id_carte in reponses:
        return False
    reponses[id_carte] = choix
    return True


def reponse_du_swipe(evenement, id_carte):
    """Choix envoyé par le composant pour la carte affichée, sinon None.

    evenement = {"id": …, "choix": "oui" | "non"} ; un message qui parle d'une autre carte est ignoré.
    """
    if not isinstance(evenement, dict):
        return None
    if str(evenement.get("id")) != str(id_carte) or evenement.get("choix") not in CHOIX_SWIPE:
        return None
    return evenement["choix"]


CSS = """
:host { display: block; }
.zone {
    position: relative; min-height: 260px; display: flex; align-items: center; justify-content: center;
    overflow: visible; padding: 8px 0 4px 0;
}
.carte {
    position: relative; width: 100%; box-sizing: border-box; min-height: 240px;
    display: flex; align-items: center; justify-content: center; text-align: center;
    padding: 40px 32px; border-radius: 24px;
    background: var(--st-secondary-background-color);
    border: 1px solid color-mix(in srgb, var(--st-text-color) 12%, transparent);
    box-shadow: 0 1px 2px rgba(20, 20, 31, 0.06), 0 10px 30px rgba(20, 20, 31, 0.10);
    color: var(--st-text-color);
    font-family: 'Source Sans 3', 'Segoe UI', sans-serif;
    font-size: 1.75rem; font-weight: 700; line-height: 1.25; letter-spacing: -0.015em;
    cursor: grab; user-select: none; -webkit-user-select: none; touch-action: pan-y;
    transition: transform 0.25s ease, opacity 0.25s ease;
    will-change: transform;
}
.carte.glisse { transition: none; cursor: grabbing; }
.carte:focus-visible { outline: 3px solid var(--st-primary-color); outline-offset: 4px; }
.bandeau {
    position: absolute; top: 18px; padding: 6px 14px; border-radius: 999px; border: 3px solid;
    font-family: 'Source Sans 3', 'Segoe UI', sans-serif; font-size: 1rem; font-weight: 800; letter-spacing: 0.02em;
    opacity: 0; pointer-events: none; text-transform: uppercase;
}
.bandeau.oui { left: 18px; color: #17693F; border-color: #17693F; background: #E3F7EC; transform: rotate(-10deg); }
.bandeau.non { right: 18px; color: #B42318; border-color: #B42318; background: #FDECEA; transform: rotate(10deg); }
.aide {
    margin: 10px 0 0 0; text-align: center; font-family: 'Source Sans 3', 'Segoe UI', sans-serif; font-size: 0.85rem;
    color: color-mix(in srgb, var(--st-text-color) 70%, transparent);
}
@media (max-width: 640px) {
    .carte { font-size: 1.35rem; padding: 28px 20px; min-height: 200px; }
    .zone { min-height: 220px; }
}
@media (prefers-reduced-motion: reduce) {
    .carte { transition: opacity 0.15s linear; }
}
"""

JS = """
export default function (component) {
    const { data, parentElement, setTriggerValue } = component;
    const seuil = data.seuil;
    // Ne pas vider parentElement (il contient la CSS du composant) : on remplace seulement notre racine.
    const ancienne = parentElement.querySelector('.racine-swipe');
    if (ancienne) ancienne.remove();
    const racine = document.createElement('div');
    racine.className = 'racine-swipe';

    const zone = document.createElement('div');
    zone.className = 'zone';
    const carte = document.createElement('div');
    carte.className = 'carte';
    carte.tabIndex = 0;
    carte.setAttribute('role', 'group');
    carte.setAttribute('aria-label', 'Situation à swiper : à droite ça m’intéresse, à gauche pas pour moi');
    carte.dataset.id = data.id;
    const texte = document.createElement('span');
    texte.textContent = data.texte;
    const oui = document.createElement('div');
    oui.className = 'bandeau oui';
    oui.textContent = 'J’aime 👍';
    const non = document.createElement('div');
    non.className = 'bandeau non';
    non.textContent = 'Pas pour moi 👎';
    carte.append(oui, non, texte);
    zone.append(carte);
    const aide = document.createElement('p');
    aide.className = 'aide';
    aide.textContent = 'Glisse la carte : → j’aime, ← pas pour moi (ou flèches du clavier)';
    racine.append(zone, aide);
    parentElement.append(racine);

    // Le composant est chargé : la carte de secours (texte seul) peut être masquée.
    document.body.setAttribute('data-swipe-pret', 'oui');

    let depart = null, dx = 0, envoye = false;
    const reduit = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

    function dessiner(x) {
        const largeur = carte.offsetWidth || 1;
        const part = Math.max(-1, Math.min(1, x / (largeur * seuil)));
        carte.style.transform = `translateX(${x}px) rotate(${part * 8}deg)`;
        oui.style.opacity = Math.max(0, part);
        non.style.opacity = Math.max(0, -part);
    }

    function envoyer(choix) {
        if (envoye) return;
        envoye = true;
        const sens = choix === 'oui' ? 1 : -1;
        carte.classList.remove('glisse');
        oui.style.opacity = choix === 'oui' ? 1 : 0;
        non.style.opacity = choix === 'non' ? 1 : 0;
        if (reduit) {
            carte.style.opacity = 0;
        } else {
            carte.style.transform = `translateX(${sens * (window.innerWidth + carte.offsetWidth)}px) rotate(${sens * 20}deg)`;
        }
        setTimeout(() => setTriggerValue('choix', { id: data.id, choix }), reduit ? 120 : 230);
    }

    function relacher() {
        if (depart === null) return;
        depart = null;
        const largeur = carte.offsetWidth || 1;
        if (Math.abs(dx) >= largeur * seuil) {
            envoyer(dx > 0 ? 'oui' : 'non');
        } else {
            carte.classList.remove('glisse');
            dx = 0;
            dessiner(0);
        }
    }

    carte.addEventListener('pointerdown', (e) => {
        if (envoye || (e.pointerType === 'mouse' && e.button !== 0)) return;
        depart = e.clientX;
        dx = 0;
        carte.classList.add('glisse');
        try { carte.setPointerCapture(e.pointerId); } catch (_) {}
    });
    carte.addEventListener('pointermove', (e) => {
        if (depart === null || envoye) return;
        dx = e.clientX - depart;
        dessiner(dx);
    });
    carte.addEventListener('pointerup', relacher);
    carte.addEventListener('pointercancel', relacher);
    carte.addEventListener('lostpointercapture', relacher);

    function clavier(e) {
        const cible = e.target;
        const tag = cible && cible.tagName ? cible.tagName.toLowerCase() : '';
        if (tag === 'input' || tag === 'textarea' || (cible && cible.isContentEditable)) return;
        if (e.key === 'ArrowRight') { e.preventDefault(); envoyer('oui'); }
        else if (e.key === 'ArrowLeft') { e.preventDefault(); envoyer('non'); }
    }
    document.addEventListener('keydown', clavier);

    return () => document.removeEventListener('keydown', clavier);
}
"""

_composant = st.components.v2.component("chemins_carte_swipe", css=CSS, js=JS)


def carte_swipe(id_carte, texte):
    """Affiche la carte à swiper ; renvoie "oui" / "non" si la carte vient d'être swipée, sinon None."""
    try:
        resultat = _composant(
            key=f"swipe_{id_carte}",
            data={"id": str(id_carte), "texte": str(texte), "seuil": SEUIL},
            on_choix_change=lambda: None,
        )
    except Exception:  # composant indisponible : les boutons restent utilisables
        return None
    return reponse_du_swipe(getattr(resultat, "choix", None), id_carte)
