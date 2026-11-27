import pytest
from src.difuso import evaluar, mu_exceso, mu_amplitud


@pytest.mark.parametrize("exceso, amplitud, esperado, cat", [
    (0, 60, 12.5, "baja"),            # C1
    (50, 60, 91 / 1.5, "media"),      # C2 (≈ 60.67)
    (80, 100, 91.25, "alta"),         # C3
    (20, 50, 42 / 1.8, "baja"),       # caso de traslape (≈ 23.33)
])
def test_casos_a_mano(exceso, amplitud, esperado, cat):
    r = evaluar(exceso, amplitud)
    assert r.prioridad == pytest.approx(esperado, abs=1e-6)
    assert r.categoria == cat


def test_cobertura_extremos():
    for x in (0, 10, 35, 60, 500):
        assert sum(mu_exceso(x).values()) == pytest.approx(1.0)
    for x in (0, 30, 70, 110, 500):
        assert sum(mu_amplitud(x).values()) == pytest.approx(1.0)