import pandas as pd
import mlflow
import mlflow.sklearn
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score
from xgboost import XGBClassifier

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

mlflow.set_tracking_uri("sqlite:///mlflow.db")
mlflow.set_experiment("water-potability")

for name, model in models.items():
    with mlflow.start_run(run_name=name):
        model.fit(X_train, y_train)
        pred = model.predict(X_test)
        metrics = {
            "accuracy": accuracy_score(y_test, pred),
            "precision": precision_score(y_test, pred),
            "recall": recall_score(y_test, pred),
            "f1": f1_score(y_test, pred),
            "roc_auc": roc_auc_score(y_test, model.predict_proba(X_test)[:, 1]),
        }
        mlflow.log_params(model.steps[-1][1].get_params())
        mlflow.log_metrics(metrics)
        mlflow.sklearn.log_model(model, name="model",
                                 serialization_format="cloudpickle")
        print(name, "-> f1:", round(metrics["f1"], 3))