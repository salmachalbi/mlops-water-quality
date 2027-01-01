"""Entraînement dans la CI (TP6).

Ré-entraîne les trois essais de training/train_mlflow.py, les suit dans MLflow,
retient le meilleur selon le F1, vérifie un seuil minimal de qualité puis
exporte le modèle dans api/model (celui que l'image Docker embarque).

Lancement depuis la racine du dépôt :  python ci/entrainer_ci.py
"""
import os
import shutil
import sys

import mlflow
import mlflow.sklearn
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score, recall_score, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from xgboost import XGBClassifier

F1_MIN = float(os.getenv("F1_MIN", "0.40"))      # porte de qualité : en dessous, la CI échoue
EXPORT_DIR = "api/model"

df = pd.read_csv("data/water.csv")
X, y = df.drop(columns="Potability"), df["Potability"]
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y)
ratio = (y_train == 0).sum() / (y_train == 1).sum()

def median():
    return SimpleImputer(strategy="median")

models = {
    "logistic_regression": make_pipeline(median(), StandardScaler(),
        LogisticRegression(max_iter=1000, class_weight="balanced")),
    "random_forest": make_pipeline(median(),
        RandomForestClassifier(n_estimators=300, min_samples_leaf=5,
                               class_weight="balanced", random_state=42)),
    "xgboost": make_pipeline(median(),
        XGBClassifier(n_estimators=200, max_depth=4, learning_rate=0.05,
                      scale_pos_weight=ratio, random_state=42)),
}

mlflow.set_tracking_uri(os.getenv("MLFLOW_TRACKING_URI", "sqlite:///mlflow.db"))
mlflow.set_experiment("water-potability-ci")

best_name, best_f1, best_model = None, -1.0, None
for name, model in models.items():
    with mlflow.start_run(run_name=f"ci_{name}"):
        model.fit(X_train, y_train)
        pred = model.predict(X_test)
        metrics = {
            "f1": f1_score(y_test, pred),
            "recall": recall_score(y_test, pred),
            "roc_auc": roc_auc_score(y_test, model.predict_proba(X_test)[:, 1]),
        }
        mlflow.log_params(model.steps[-1][1].get_params())
        mlflow.log_metrics(metrics)
        print(f"{name:20s} f1={metrics['f1']:.3f} recall={metrics['recall']:.3f} "
              f"roc_auc={metrics['roc_auc']:.3f}")
        if metrics["f1"] > best_f1:
            best_name, best_f1, best_model = name, metrics["f1"], model

print(f"Meilleur modele : {best_name} (f1={best_f1:.3f}, seuil={F1_MIN})")
if best_f1 < F1_MIN:
    sys.exit(f"ECHEC : F1 {best_f1:.3f} inferieur au seuil {F1_MIN}")

shutil.rmtree(EXPORT_DIR, ignore_errors=True)
mlflow.sklearn.save_model(best_model, EXPORT_DIR, serialization_format="cloudpickle")
print("Modele exporte dans", EXPORT_DIR)
