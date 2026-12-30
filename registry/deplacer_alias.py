import mlflow
from mlflow import MlflowClient

mlflow.set_tracking_uri("sqlite:///mlflow.db")
client = MlflowClient()
NAME = "water-model"

# Récupérer le champion actuel
actuel = client.get_model_version_by_alias(NAME, "champion").version
print("Champion actuel : version", actuel)

# enregistrer random_forest comme nouvelle version
runs = mlflow.search_runs(experiment_names=["water-potability"],
                          filter_string="tags.mlflow.runName = 'random_forest'")
v = mlflow.register_model(f"runs:/{runs.iloc[0]['run_id']}/model", NAME).version

# Déplacer l'alias vers Random Forest
client.set_registered_model_alias(NAME, "champion", v)
print("Apres deplacement :", client.get_model_version_by_alias(NAME, "champion").version)

# retour arriere
client.set_registered_model_alias(NAME, "champion", actuel)
print("Apres retour :", client.get_model_version_by_alias(NAME, "champion").version)