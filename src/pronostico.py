from dataclasses import dataclass

import numpy as np
import torch
from chronos import BaseChronosPipeline

from config import CUANTILES, MODELO_ID, LONGITUD_CONTEXTO


@dataclass
class Pronostico:
    p10: float
    p50: float
    p90: float


def cargar_modelo():
    """Descarga el modelo la primera vez; después corre desde la caché local."""
    return BaseChronosPipeline.from_pretrained(
        MODELO_ID, device_map="cpu", torch_dtype=torch.float32)


def pronosticar(modelo, contexto):
    """Pronóstico del siguiente intervalo de 10 min a partir de 144 lecturas."""
    contexto = np.asarray(contexto, dtype=np.float32)
    if contexto.shape != (LONGITUD_CONTEXTO,) or np.isnan(contexto).any():
        raise ValueError(f"Se requieren {LONGITUD_CONTEXTO} lecturas sin huecos.")

    cuantiles, _ = modelo.predict_quantiles(
        inputs=torch.tensor(contexto),
        prediction_length=1,
        quantile_levels=CUANTILES,
    )
    # forma: (series, horizonte, cuantiles) -> una serie, un paso
    p10, p50, p90 = (float(v) for v in cuantiles[0, 0])
    return Pronostico(p10, p50, p90)