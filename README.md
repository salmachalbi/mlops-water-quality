# Water Quality Prediction (MLOps)

![CI](https://github.com/salmachalbi/mlops-water-quality/actions/workflows/ci.yml/badge.svg?branch=develop)

Prédire si une eau est **potable (1)** ou **non potable (0)** à partir de 9 mesures physico-chimiques.

## Chaîne MLOps

```mermaid
flowchart LR
    A[Données<br>TP1] --> B[Suivi MLflow<br>TP3] --> C[Registry + API<br>TP4] --> D[Docker<br>TP5] --> E[CI/CD<br>TP6] --> F[Kubernetes<br>TP7]
```

Git et GitHub (TP2) : une branche par partie (`projet-modele`, `projet-api`, `projet-docker`,
`projet-cicd`, `projet-k8s`), fusionnée dans `develop` (= dernière version).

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

## Utilisation en local
```powershell
python training\train_mlflow.py       # entraîner et suivre les essais
python registry\register_model.py     # définir le champion
python registry\exporter_modele.py    # exporter vers api/model
uvicorn api.app:app --port 8000       # lancer l'API
python -m pytest tests -v             # tests
```

Documentation de l'API : http://localhost:8000/docs (`/health`, `/info`, `/predict`)

## Docker (TP5)
Tout démarre en une commande (API + MLflow) :
```powershell
docker compose -f docker/docker-compose.yml up -d --build
```
- API : http://localhost:8000/docs
- MLflow : http://localhost:5000
- Arrêt : `docker compose -f docker/docker-compose.yml down`

## CI/CD (TP6)
- **GitHub Actions** (`.github/workflows/ci.yml`) : installation → entraînement (`ci/entrainer_ci.py`,
  porte de qualité F1 ≥ 0.40) → tests pytest → construction et test de l'image →
  publication sur **GHCR** (`ghcr.io/salmachalbi/mlops-water-quality`) à chaque push sur `develop`.
- **Jenkins** (`Jenkinsfile`) : mêmes étapes, déclenché par webhook GitHub.

## Kubernetes (TP7, bonus)
```powershell
kubectl apply -f k8s/
kubectl rollout status deployment/water-api
```
3 réplicas, sondes `/health`, ressources limitées, mise à jour sans coupure (`maxUnavailable: 0`).

Détails, commandes de démonstration et questions fréquentes : [docs/GUIDE_DOCKER_CICD_K8S.md](docs/GUIDE_DOCKER_CICD_K8S.md)

## Structure
| Dossier | Contenu |
|---|---|
| `data/`, `notebooks/` | Données et exploration (TP1) |
| `training/` | Entraînement avec MLflow (TP3) |
| `registry/` | Registry, alias et export (TP4) |
| `api/`, `tests/` | API FastAPI et tests (TP4, TP6) |
| `docker/` | Dockerfile et docker-compose.yml (TP5) |
| `.github/workflows/`, `ci/`, `Jenkinsfile` | CI/CD (TP6) |
| `k8s/` | Manifestes Kubernetes (TP7, bonus) |
| `docs/` | Documentation |

Aucun secret dans le dépôt : GHCR utilise `GITHUB_TOKEN` (Actions) et un identifiant Jenkins.
