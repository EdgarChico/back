import os
import joblib
import pandas as pd

def cargar_modelo():
    ruta = os.path.join(os.path.dirname(__file__), "modelo.pkl")
    return joblib.load(ruta)

def evaluar_ml(vector):
    modelo = cargar_modelo()
    df = pd.DataFrame([vector], columns=modelo.feature_names_in_)
    pred = modelo.predict(df)[0]
    return int(pred), vector
