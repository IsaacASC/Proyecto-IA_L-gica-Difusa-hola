from dataclasses import dataclass, field

from config import (EXCESO_CORTES, AMPLITUD_CORTES,
                    MATRIZ_SUGENO, CORTES_PRIORIDAD)

TERMINOS_EXCESO = ("bajo", "medio", "alto")
TERMINOS_AMPLITUD = ("estrecha", "media", "amplia")


# --- Formas básicas ---------------------------------------------------
def _hombro_izq(x, a, b):
    """1 hasta a, baja linealmente hasta 0 en b."""
    if x <= a:
        return 1.0
    if x >= b:
        return 0.0
    return (b - x) / (b - a)


def _triangulo(x, a, b, c):
    """0 en a, pico 1 en b, 0 en c."""
    if x <= a or x >= c:
        return 0.0
    if x <= b:
        return (x - a) / (b - a)
    return (c - x) / (c - b)


def _hombro_der(x, b, c):
    """0 hasta b, sube linealmente hasta 1 en c y se queda en 1."""
    if x <= b:
        return 0.0
    if x >= c:
        return 1.0
    return (x - b) / (c - b)


# --- Fuzzificación ----------------------------------------------------
def mu_exceso(x):
    a = EXCESO_CORTES["bajo_fin"]
    b = EXCESO_CORTES["medio_pico"]
    c = EXCESO_CORTES["alto_ini"]
    return {"bajo": _hombro_izq(x, a, b),
            "medio": _triangulo(x, a, b, c),
            "alto": _hombro_der(x, b, c)}


def mu_amplitud(x):
    a = AMPLITUD_CORTES["estrecha_fin"]
    b = AMPLITUD_CORTES["media_pico"]
    c = AMPLITUD_CORTES["amplia_ini"]
    return {"estrecha": _hombro_izq(x, a, b),
            "media": _triangulo(x, a, b, c),
            "amplia": _hombro_der(x, b, c)}


# --- Resultado con traza ---------------------------------------------
@dataclass
class ReglaActivada:
    exceso: str
    amplitud: str
    w: float
    z: float


@dataclass
class ResultadoDifuso:
    exceso: float
    amplitud: float
    mu_exceso: dict
    mu_amplitud: dict
    reglas: list = field(default_factory=list)
    numerador: float = 0.0
    denominador: float = 0.0
    prioridad: float = 0.0
    categoria: str = ""


def categoria(prioridad):
    bajo_medio, medio_alto = CORTES_PRIORIDAD
    if prioridad < bajo_medio:
        return "baja"
    if prioridad < medio_alto:
        return "media"
    return "alta"


# --- Inferencia de Sugeno --------------------------------------------
def evaluar(exceso, amplitud):
    m_e = mu_exceso(exceso)
    m_a = mu_amplitud(amplitud)

    reglas = []
    for i, te in enumerate(TERMINOS_EXCESO):
        for j, ta in enumerate(TERMINOS_AMPLITUD):
            w = min(m_e[te], m_a[ta])          # AND = mínimo
            if w > 0:
                reglas.append(ReglaActivada(te, ta, w, MATRIZ_SUGENO[i][j]))

    num = sum(r.w * r.z for r in reglas)
    den = sum(r.w for r in reglas)
    if den == 0:
        raise ValueError("Ninguna regla se activó: revisa las entradas.")

    prioridad = num / den                       # promedio ponderado
    return ResultadoDifuso(exceso, amplitud, m_e, m_a, reglas,
                           num, den, prioridad, categoria(prioridad))