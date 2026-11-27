from datasets import load_dataset
from pathlib import Path
import pandas as pd
Path("data").mkdir(exist_ok=True)

# 1. Cargar el dataset desde Hugging Face
ds = load_dataset(
    "hoangbang/smart-home-energy-prediction",
    split="train"           # Solo los datos de entrenamiento
)

# 2. Convertir los datos a un DataFrame de pandas
df = ds.to_pandas()

# 3. Conservar únicamente las columnas necesarias
df = df[["date", "Appliances"]]

# 4. Comprobar que las fechas tienen un formato válido
df["date"] = pd.to_datetime(df["date"], errors="raise")     # o bueno, convertir la columna de fechas a formato de fecha y hora

# 5. Guardar los datos en un archivo CSV
df.to_csv("data/appliances_train.csv", index=False)

# 6. Mostrar información para revisar los datos
print("Primeros registros:")
print(df.head())

print("\nNúmero de registros:", len(df))

print("\nTipos de datos:")
print(df.dtypes)

print("\nFecha inicial:", df["date"].min())
print("Fecha final:", df["date"].max())

print("\nArchivo CSV guardado correctamente.")



