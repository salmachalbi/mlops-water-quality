# Water Quality Prediction (MLOps)

Prédire si une eau est **potable (1)** ou **non potable (0)** à partir de 9 mesures physico-chimiques.

## Chaîne MLOps

```mermaid
flowchart LR
    A[Données] --> B[Suivi MLflow] --> C[Registry + API] --> D[Docker] --> E[CI/CD]
```

Git et GitHub : une branche par partie, fusionnée dans `develop`.

## Données
- 3276 échantillons, 9 variables, 39 % potables
- Valeurs manquantes (`ph`, `Sulfate`, `Trihalomethanes`) : médiane apprise sur le train

## Résultats (jeu de test, 20 %)

| Modèle | F1 | Recall | ROC AUC |
|---|---|---|---|
| **XGBoost (champion)** | 0.490 | 0.48 | 0.64 |
| Random Forest | 0.489 | 0.42 | 0.66 |
| Régression logistique | 0.466 | 0.53 | 0.55 |

**Limite :** les scores sont modestes. Ce modèle ne doit pas servir à décider si une eau est réellement buvable.

## Installation (Python 3.10, Windows)
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
```

## Utilisation
```powershell
python training\train_mlflow.py       # entraîner et suivre les essais
python registry\register_model.py     # définir le champion
python registry\exporter_modele.py    # exporter vers api/model
uvicorn api.app:app --port 8000       # lancer l'API
python -m pytest tests -v             # tests
```

Documentation de l'API : http://localhost:8000/docs (`/health`, `/predict`)

## Structure
| Dossier | Contenu |
|---|---|
| `data/`, `notebooks/` | Données et exploration |
| `training/` | Entraînement avec MLflow |
| `registry/` | Registry, alias et export |
| `api/`, `tests/` | API FastAPI et tests |
