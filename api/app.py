from pathlib import Path
from typing import Optional
import mlflow.sklearn
import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI(title="API Water Potability")
model = mlflow.sklearn.load_model(str(Path(__file__).parent / "model"))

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

@app.post("/predict")
def predict(water: Water):
    row = pd.DataFrame([water.model_dump()], dtype=float)
    result = int(model.predict(row)[0])
    return {"potability": result,
            "message": "Eau potable" if result == 1 else "Eau non potable"}