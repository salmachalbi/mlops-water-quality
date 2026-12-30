import mlflow
from mlflow import MlflowClient

mlflow.set_tracking_uri("sqlite:///mlflow.db")

# meilleur run selon le F1
runs = mlflow.search_runs(experiment_names=["water-potability"],
                          order_by=["metrics.f1 DESC"])
best = runs.iloc[0]
print("Meilleur run :", best["tags.mlflow.runName"])

result = mlflow.register_model(f"runs:/{best['run_id']}/model", "water-model")
MlflowClient().set_registered_model_alias("water-model", "champion", result.version)
print("champion -> version", result.version)