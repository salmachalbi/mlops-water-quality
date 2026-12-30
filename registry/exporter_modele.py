import shutil
import mlflow
import mlflow.sklearn

mlflow.set_tracking_uri("sqlite:///mlflow.db")
model = mlflow.sklearn.load_model("models:/water-model@champion")
shutil.rmtree("api/model", ignore_errors=True)
mlflow.sklearn.save_model(model, "api/model", serialization_format="cloudpickle")
print("Modele exporte dans api/model")