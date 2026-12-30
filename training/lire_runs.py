import mlflow

mlflow.set_tracking_uri("sqlite:///mlflow.db")

runs = mlflow.search_runs(
    experiment_names=["water-potability"],
    order_by=["metrics.f1 DESC"]
)

print(runs[["tags.mlflow.runName", "metrics.f1", "metrics.recall",
            "metrics.roc_auc"]].to_string(index=False))

print("Meilleur run :", runs.iloc[0]["tags.mlflow.runName"])
print("Run ID :", runs.iloc[0]["run_id"])