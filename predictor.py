"""Inference using the saved feature order and model; no training."""
from pathlib import Path
import joblib
import numpy as np

ROOT = Path(__file__).resolve().parent

def load_model():
    artifact = joblib.load(ROOT / 'model.joblib')
    model, features = artifact['model'], list(artifact['features'])
    if len(features) != 377 or model.n_features_in_ != 377 or len(model.classes_) != 640:
        raise ValueError('A modell szerkezete nem megfelelő.')
    return model, features

def predict(model, features, symptoms):
    if not symptoms:
        raise ValueError('Válassz legalább egy tünetet!')
    positions = {name: i for i, name in enumerate(features)}
    if len(set(symptoms)) != len(symptoms) or any(s not in positions for s in symptoms):
        raise ValueError('Ismeretlen vagy ismétlődő tünet.')
    row = np.zeros((1, len(features)), dtype=np.float32)
    for symptom in symptoms:
        row[0, positions[symptom]] = 1
    scores = model.predict_proba(row)[0]
    top = np.argsort(-scores, kind='stable')[:5]
    return [{'Betegség': str(model.classes_[i]), 'Modellpontszám (%)': float(scores[i] * 100)} for i in top]
