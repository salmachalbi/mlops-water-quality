import os
from pathlib import Path
from typing import Optional
import mlflow.sklearn
import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel, Field

# Configuration par variables d'environnement (Docker Compose, ConfigMap Kubernetes)
MODEL_PATH = os.getenv("MODEL_PATH", str(Path(__file__).parent / "model"))
APP_ENV = os.getenv("APP_ENV", "local")
MODEL_NAME = os.getenv("MODEL_NAME", "water-model")
APP_VERSION = os.getenv("APP_VERSION", "1.0.0")

app = FastAPI(title="API Water Potability", version=APP_VERSION)
model = mlflow.sklearn.load_model(MODEL_PATH)

class Water(BaseModel):
    ph: Optional[float] = Field(None, ge=0, le=14)
    Hardness: float = Field(ge=0)
    Solids: float = Field(ge=0)
    Chloramines: float = Field(ge=0)
    Sulfate: Optional[float] = Field(None, ge=0)
    Conductivity: float = Field(ge=0)
    Organic_carbon: float = Field(ge=0)
    Trihalomethanes: Optional[float] = Field(None, ge=0)
    Turbidity: float = Field(ge=0)

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/info")
def info():
    return {"model": MODEL_NAME,
            "algorithm": type(model.steps[-1][1]).__name__,
            "environment": APP_ENV,
            "version": APP_VERSION}

@app.post("/predict")
def predict(water: Water):
    row = pd.DataFrame([water.model_dump()], dtype=float)
    result = int(model.predict(row)[0])
    return {"potability": result,
            "message": "Eau potable" if result == 1 else "Eau non potable"}
