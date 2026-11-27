# Chemins (nom provisoire) — hackathon ENSAI

Appli d'orientation : quiz de cartes → 3 domaines expliqués → formations réelles (Parcoursup 2025).
Spécification : [docs/CAHIER_DES_CHARGES.md](docs/CAHIER_DES_CHARGES.md).

## Installation (une fois)

Prérequis : Python 3.11 (python.org, cocher « Add Python to PATH »).

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

(Si PowerShell refuse d'activer : `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`.)

## Lancer

```powershell
.venv\Scripts\Activate.ps1
streamlit run app/main.py
```

L'appli s'ouvre sur http://localhost:8501.

## Tests

```powershell
pytest -q
```

## Structure

```
app/main.py        point d'entrée Streamlit (démarrage → quiz → résultat)
app/pages/         écrans supplémentaires
engine/profil.py   calcul des scores RIASEC et des domaines
engine/formations.py, engine/chemins.py
scripts/           préparation des données
data/              CSV (data/raw/ ignoré par git)
tests/             pytest
status/            statut de chacun
```
