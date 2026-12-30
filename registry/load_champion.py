import mlflow
import mlflow.sklearn
import pandas as pd

mlflow.set_tracking_uri("sqlite:///mlflow.db")
model = mlflow.sklearn.load_model("models:/water-model@champion")

sample = pd.read_csv("data/water.csv").drop(columns="Potability").head(1)
print("Modele :", type(model.steps[-1][1]).__name__)
print("Prediction :", int(model.predict(sample)[0]))