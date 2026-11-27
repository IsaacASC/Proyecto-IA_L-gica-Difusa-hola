import pytest
from src.recomendaciones import evaluar_reglas, mu_temperatura_baja


@pytest.mark.parametrize("t, esperado", [
    (18, 1.0), (20, 1.0), (21, 0.75), (23, 0.25), (24, 0.0), (26, 0.0)])
def test_rampa_temperatura(t, esperado):
    assert mu_temperatura_baja(t) == pytest.approx(esperado)


def _por_id(resultados):
    return {r.id: r for r in resultados}


def test_c2_activa_r1_con_grado_075():
    hechos = {"ac_encendido": True, "ac_temperatura": 21,
              "habitacion_ocupada": True}
    r = _por_id(evaluar_reglas(hechos))
    assert r["R1"].estado == "activada"
    assert r["R1"].grado == pytest.approx(0.75)


def test_c4_temperatura_desconocida_deja_r1_pendiente():
    hechos = {"ac_encendido": True, "ac_temperatura": None,
              "habitacion_ocupada": True}
    r = _por_id(evaluar_reglas(hechos))
    assert r["R1"].estado == "pendiente"
    assert len(r["R1"].por_confirmar) == 1


def test_ac_apagado_no_aplica_aunque_falte_temperatura():
    hechos = {"ac_encendido": False, "ac_temperatura": None}
    assert "R1" not in _por_id(evaluar_reglas(hechos))


def test_orden_activadas_antes_que_pendientes():
    hechos = {"ac_encendido": True, "ac_temperatura": 21,
              "habitacion_ocupada": False}   # R1 (0.75) y R2 (1.0) activas
    ids = [r.id for r in evaluar_reglas(hechos)]
    assert ids.index("R2") < ids.index("R1")   # mayor grado primero

def test_cargador_desconectado_no_aplica_aunque_falte_equipo_cargado():
hechos = {"cargador_conectado": False, "equipo_cargado": None}
assert "R5" not in _por_id(evaluar_reglas(hechos))