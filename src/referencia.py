"""
def calcular_referencia(df, t_objetivo) -> float | None: ...      # mediana 14 días; None si falta
def calcular_entradas(p, ref) -> EntradasDifusas | None: ...      # exceso y amplitud; None si ref falta o es 0
"""
from dataclasses import dataclass

from src.datos import _fechas_referencia


@dataclass
class EntradasDifusas:
    exceso: float       # %
    amplitud: float     # %


def calcular_referencia(serie, t_objetivo):
    """Mediana de la misma franja en los 14 días previos; None si falta alguna."""
    valores = serie.reindex(_fechas_referencia(t_objetivo))
    if valores.isna().any():
        return None
    return float(valores.median())


def calcular_entradas(p10, p50, p90, referencia):
    """Exceso y amplitud en %; None si la referencia falta o vale cero."""
    if referencia is None or referencia == 0:
        return None
    exceso = max(0.0, (p50 - referencia) / referencia * 100)
    amplitud = (p90 - p10) / referencia * 100
    return EntradasDifusas(exceso, amplitud)