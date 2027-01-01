"""Tests lancés par la CI (TP6) : le modèle exporté dans api/model est-il utilisable ?"""
from pathlib import Path

import mlflow.sklearn
import pandas as pd
import pytest
from sklearn.metrics import f1_score
from sklearn.model_selection import train_test_split

ROOT = Path(__file__).resolve().parents[1]
MODEL_DIR = ROOT / "api" / "model"
F1_MIN = 0.40


@pytest.fixture(scope="module")
def model():
    return mlflow.sklearn.load_model(str(MODEL_DIR))


@pytest.fixture(scope="module")
def data():
    df = pd.read_csv(ROOT / "data" / "water.csv")
    return df.drop(columns="Potability"), df["Potability"]


def test_model_files_exist():
    assert (MODEL_DIR / "MLmodel").exists()
    assert (MODEL_DIR / "model.pkl").exists()


def test_data_schema(data):
    X, y = data
    assert list(X.columns) == ["ph", "Hardness", "Solids", "Chloramines", "Sulfate",
                               "Conductivity", "Organic_carbon", "Trihalomethanes",
                               "Turbidity"]
    assert set(y.unique()) == {0, 1}


def test_predictions_are_binary(model, data):
    X, _ = data
    pred = model.predict(X.head(50))
    assert len(pred) == 50
    assert set(pred).issubset({0, 1})


def test_handles_missing_values(model, data):
    X, _ = data
    row = X.head(1).copy()
    row[["ph", "Sulfate", "Trihalomethanes"]] = float("nan")
    assert int(model.predict(row)[0]) in (0, 1)


def test_quality_gate(model, data):
    X, y = data
    _, X_test, _, y_test = train_test_split(X, y, test_size=0.2, random_state=42,
                                            stratify=y)
    assert f1_score(y_test, model.predict(X_test)) >= F1_MIN
