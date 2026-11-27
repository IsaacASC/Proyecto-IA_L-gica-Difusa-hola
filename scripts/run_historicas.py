import pandas as pd

from src.datos import (cargar_historico, obtener_contexto,
                       siguiente_corte_valido, PASO)
from src.pronostico import cargar_modelo, pronosticar
from src.referencia import calcular_referencia, calcular_entradas
from src.difuso import evaluar

CORTES = {"H1": "2016-02-15 06:50",
          "H2": "2016-03-15 13:50",
          "H3": "2016-04-15 18:40"}

serie = cargar_historico("data/appliances_train.csv")
modelo = cargar_modelo()
filas = []

for caso, corte_original in CORTES.items():
    # 1) Corte válido (se registra si hubo cambio)
    corte, cambio = siguiente_corte_valido(serie, corte_original)
    objetivo = corte + PASO

    # 2) Pronóstico, referencia, entradas y prioridad (SIN la lectura real)
    p = pronosticar(modelo, obtener_contexto(serie, corte))
    ref = calcular_referencia(serie, objetivo)
    entradas = calcular_entradas(p.p10, p.p50, p.p90, ref)
    res = evaluar(entradas.exceso, entradas.amplitud)

    # 3) Solo ahora se revela la lectura real y se calculan los errores
    real = float(serie[objetivo])
    ultima = float(serie[corte])

    filas.append({
        "caso": caso, "corte": corte, "objetivo": objetivo, "cambio": cambio,
        "P10": p.p10, "P50": p.p50, "P90": p.p90, "referencia": ref,
        "exceso_%": entradas.exceso, "amplitud_%": entradas.amplitud,
        "prioridad": res.prioridad, "categoria": res.categoria,
        "real": real, "ultima_lectura": ultima,
        "err_chronos": abs(p.p50 - real),
        "err_persistencia": abs(ultima - real),
    })

    print(f"\n=== {caso} | corte {corte} -> objetivo {objetivo} ===")
    print(f"mu_exceso   : {res.mu_exceso}")
    print(f"mu_amplitud : {res.mu_amplitud}")
    for r in res.reglas:
        print(f"  regla {r.exceso}-{r.amplitud}: w={r.w:.3f}, z={r.z}")
    print(f"  suma(w*z)={res.numerador:.3f}  suma(w)={res.denominador:.3f}")
    print(f"  prioridad = {res.prioridad:.2f} ({res.categoria})")

tabla = pd.DataFrame(filas)
pd.set_option("display.width", 200)
print("\n", tabla.round(2).to_string(index=False))
tabla.round(3).to_csv("reportes/resultados_historicas.csv", index=False)