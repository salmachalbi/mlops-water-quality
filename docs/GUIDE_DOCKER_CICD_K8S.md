# Guide : Docker, CI/CD et Kubernetes 

---

## 1. Docker 

### Fichiers
| Fichier | Rôle |
|---|---|
| `docker/Dockerfile` | Image de l'API : `python:3.10-slim` (même Python que l'entraînement), dépendances, code `api/` + modèle exporté `api/model`, utilisateur non root, `HEALTHCHECK` sur `/health` |
| `docker/docker-compose.yml` | Deux services : `api` (port 8000) et `mlflow` (port 5000, volume `mlflow-data`) |
| `.dockerignore` | Exclut `venv/`, `mlruns/`, `mlflow.db`, `.git/`, tests, notebooks… de l'image |

### Commandes
```powershell
# Tout démarrer en une commande (depuis la racine du dépôt)
docker compose -f docker/docker-compose.yml up -d --build

docker compose -f docker/docker-compose.yml ps        # état (healthy)
docker compose -f docker/docker-compose.yml logs api  # journaux

# Tester l'API depuis le conteneur
curl.exe http://localhost:8000/health
curl.exe -X POST http://localhost:8000/predict -H "Content-Type: application/json" -d "{\"ph\":7,\"Hardness\":196,\"Solids\":20000,\"Chloramines\":7,\"Sulfate\":333,\"Conductivity\":420,\"Organic_carbon\":14,\"Trihalomethanes\":66,\"Turbidity\":4}"

docker compose -f docker/docker-compose.yml down      # arrêt (le volume MLflow est conservé)
```

Envoyer des runs au serveur MLflow du compose :
```powershell
$env:MLFLOW_TRACKING_URI = "http://localhost:5000"
python ci\entrainer_ci.py
```

### Points à savoir expliquer
- **Ordre des couches** : `requirements.txt` est copié et installé avant le code ; modifier `app.py` ne réinstalle pas les dépendances (cache).
- **`libgomp1`** : bibliothèque OpenMP requise par XGBoost, absente de l'image `slim`.
- **Non root** : limite les dégâts si le conteneur est compromis.
- **`0.0.0.0`** : uvicorn doit écouter toutes les interfaces, sinon l'API est injoignable depuis l'hôte.
- **Volume** : sans `mlflow-data`, les runs MLflow disparaissent avec le conteneur.
- **Nom de service** : dans le réseau compose, l'API joint MLflow via `http://mlflow:5000` (DNS interne).

---

## 2. CI/CD 

### GitHub Actions – `.github/workflows/ci.yml`
Déclencheurs : push sur `develop` et `projet-*`, pull request vers `develop`, lancement manuel.

| Job | Étapes |
|---|---|
| `test` | checkout → Python 3.10 (cache pip) → `pip install -r requirements-dev.txt` → `python ci/entrainer_ci.py` → `pytest` → modèle conservé en artefact |
| `docker` | récupère le modèle → `docker build` → lance le conteneur et teste `/health` et `/predict` → **si push sur develop** : connexion GHCR et `docker push` (tags `latest` et SHA du commit) |

- `ci/entrainer_ci.py` ré-entraîne les 3 essais, garde le meilleur F1 et **échoue si F1 < 0.40** (porte de qualité), puis exporte dans `api/model`.
- `tests/test_ci.py` vérifie le modèle exporté (fichiers, schéma des données, prédictions 0/1, valeurs manquantes, F1 ≥ seuil).
- Authentification GHCR : `secrets.GITHUB_TOKEN` fourni automatiquement + `permissions: packages: write`. **Aucun jeton dans le dépôt.**

Après le premier push sur `develop` : GitHub → profil → *Packages* → `mlops-water-quality`
→ *Package settings* : lier au dépôt et, pour Kubernetes sans secret, passer en **Public**.

Récupérer l'image publiée :
```powershell
docker pull ghcr.io/salmachalbi/mlops-water-quality:latest
docker run -d -p 8000:8000 ghcr.io/salmachalbi/mlops-water-quality:latest
```

### Jenkins – `Jenkinsfile`
Mêmes étapes : Checkout → Installation → Entraînement → Tests (rapport JUnit) → Image Docker → Test du conteneur → Publication GHCR (branche `develop` uniquement).

Mise en place :
1. Jenkins avec les plugins *Git*, *GitHub*, *Pipeline*, *JUnit* ; Docker et Python 3 sur l'agent.
2. *Manage Jenkins → Credentials* : ajouter `ghcr-credentials` (type *Username with password*, utilisateur GitHub + jeton classique avec la portée `write:packages`). Le jeton reste dans Jenkins, jamais dans Git.
3. Nouveau job *Multibranch Pipeline* (ou *Pipeline from SCM*) pointant sur le dépôt, script `Jenkinsfile`, cocher *GitHub hook trigger for GITScm polling*.
4. GitHub → *Settings → Webhooks → Add webhook* : URL `http://<adresse-jenkins>/github-webhook/`, type `application/json`, événement *push*. Jenkins local : exposer le port avec `ngrok http 8080` et utiliser l'URL ngrok.


---

## 3. Kubernetes (TP7, bonus)

| Fichier | Rôle |
|---|---|
| `k8s/configmap.yaml` | Variables `APP_ENV`, `MODEL_NAME`, `APP_VERSION` (lues par l'API, visibles sur `/info`) |
| `k8s/deployment.yaml` | 3 réplicas, `RollingUpdate` (`maxUnavailable: 0`, `maxSurge: 1`), sondes readiness/liveness sur `/health`, `preStop`, requests/limits CPU-mémoire |
| `k8s/service.yaml` | Service `NodePort` 30080 → port 8000 des pods prêts |

### Déployer (minikube ou Docker Desktop Kubernetes)
```powershell
minikube start
kubectl apply -f k8s/
kubectl rollout status deployment/water-api
kubectl get pods -l app=water-api
minikube service water-api --url      # ou http://localhost:30080 avec Docker Desktop
```

Paquet GHCR privé : créer le secret puis décommenter `imagePullSecrets` dans le déploiement
(taper le jeton dans le terminal, ne jamais l'écrire dans un fichier du dépôt) :
```powershell
kubectl create secret docker-registry ghcr-secret --docker-server=ghcr.io --docker-username=<compte> --docker-password=<jeton>
```

### Mise à jour sans coupure
```powershell
# Dans un 2e terminal : appels en boucle pour montrer qu'aucune requête n'échoue
while ($true) { (Invoke-RestMethod http://localhost:30080/info).version; Start-Sleep -Milliseconds 300 }

# Nouvelle image (tag = SHA publié par la CI)
kubectl set image deployment/water-api api=ghcr.io/salmachalbi/mlops-water-quality:<sha>
kubectl rollout status deployment/water-api

# Ou nouvelle configuration
kubectl apply -f k8s/configmap.yaml
kubectl rollout restart deployment/water-api

# Historique et retour arrière
kubectl rollout history deployment/water-api
kubectl rollout undo deployment/water-api
```

### Dépanner
```powershell
kubectl describe pod <pod>      # ImagePullBackOff, sondes en échec, OOMKilled
kubectl logs <pod>
kubectl get events --sort-by=.lastTimestamp
```

---

