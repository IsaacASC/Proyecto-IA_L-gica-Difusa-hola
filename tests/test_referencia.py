import pandas as pd
import pytest

from src.datos import (hay_contexto_continuo, hay_referencia_completa,
                       siguiente_corte_valido)
from src.referencia import calcular_referencia, calcular_entradas


def _serie_sintetica(dias=20, valor=80.0):
    idx = pd.date_range("2016-01-01", periods=dias * 144, freq="10min")
    return pd.Series(valor, index=idx)


@pytest.mark.parametrize("p, ref, exc, amp", [
    ((56, 80, 104), 80, 0, 60),     # C1
    ((96, 120, 144), 80, 50, 60),   # C2
    ((96, 144, 176), 80, 80, 100),  # C3
])
def test_entradas_c1_c3(p, ref, exc, amp):
    e = calcular_entradas(*p, ref)
    assert e.exceso == pytest.approx(exc)
    assert e.amplitud == pytest.approx(amp)


def test_sin_referencia():
    assert calcular_entradas(96, 120, 144, None) is None
    assert calcular_entradas(96, 120, 144, 0) is None


def test_referencia_es_mediana():
    s = _serie_sintetica()
    objetivo = pd.Timestamp("2016-01-18 18:50")
    s[objetivo - pd.Timedelta(days=3)] = 5000    # pico atípico
    assert calcular_referencia(s, objetivo) == pytest.approx(80.0)


def test_hueco_rompe_continuidad_y_corte_se_recorre():
    s = _serie_sintetica()
    corte = pd.Timestamp("2016-01-18 18:40")
    s = s.drop(corte - pd.Timedelta(minutes=50))   # hueco dentro del contexto
    assert not hay_contexto_continuo(s, corte)
    nuevo, cambio = siguiente_corte_valido(s, corte)
    assert cambio and nuevo > corte


def test_referencia_incompleta():
    s = _serie_sintetica()
    objetivo = pd.Timestamp("2016-01-18 18:50")
    s = s.drop(objetivo - pd.Timedelta(days=5))
    assert not hay_referencia_completa(s, objetivo)
    assert calcular_referencia(s, objetivo) is None