"""
Prueba de humo: scripts/prueba_chronos.py

Aquí no consulto la lectura real, para mantener el orden que pide el proyecto (pronóstico y prioridad primero, lectura real después).
"""
import pandas as pd

from src.datos import cargar_historico, obtener_contexto
from src.pronostico import cargar_modelo, pronosticar

serie = cargar_historico("data/appliances_train.csv")
modelo = cargar_modelo()

for corte in ["2016-02-15 06:50", "2016-03-15 13:50", "2016-04-15 18:40"]:
    t = pd.Timestamp(corte)
    p = pronosticar(modelo, obtener_contexto(serie, t))
    print(corte, "->", p)