import math

import pandas as pd

from src.referencia import calcular_entradas
from src.difuso import evaluar
from src.recomendaciones import evaluar_reglas

# --- Hechos de los aparatos -------------------------------------------
SIN_ALERTAS = {"ac_encendido": False, "luces_encendidas": False,
               "cargador_conectado": False}

HECHOS_C2 = {"ac_encendido": True, "ac_temperatura": 21,
             "habitacion_ocupada": True, "luces_encendidas": False,
             "cargador_conectado": False}

# C4: mismos valores, pero la temperatura pasa a desconocido
HECHOS_C4 = {**HECHOS_C2, "ac_temperatura": None}

# --- Casos: (id, descripción, (P10,P50,P90), referencia, hechos, esperado)
# esperado = (exceso %, amplitud %, prioridad)  -> None si no se calcula
CASOS = [
    ("C1", "Consumo habitual", (56, 80, 104), 80, SIN_ALERTAS,
     (0, 60, 12.5)),
    ("C2", "Exceso", (96, 120, 144), 80, HECHOS_C2,
     (50, 60, 91 / 1.5)),
    ("C3", "Exceso y banda amplia", (96, 144, 176), 80, SIN_ALERTAS,
     (80, 100, 91.25)),
    ("C4", "Dato desconocido (C2 sin temperatura)", (96, 120, 144), 80,
     HECHOS_C4, (50, 60, 91 / 1.5)),
    ("C5", "Sin referencia", (96, 120, 144), None, HECHOS_C2, None),
    ("C6", "Traslape (extra)", (76, 96, 116), 80, SIN_ALERTAS,
     (20, 50, 42 / 1.8)),
]


def cerca(a, b):
    return math.isclose(a, b, abs_tol=1e-6)


filas = []
for cid, desc, (p10, p50, p90), ref, hechos, esperado in CASOS:
    print(f"\n=== {cid} · {desc} ===")
    print(f"Pronóstico: P10={p10}  P50={p50}  P90={p90} Wh | "
          f"referencia={ref if ref is not None else 'sin dato'}")

    # --- Subsistema 1: prioridad difusa -------------------------------
    entradas = calcular_entradas(p10, p50, p90, ref)
    if entradas is None:
        print("Prioridad: SIN CALCULAR (falta la referencia).")
        exceso = amplitud = prioridad = categoria = None
        ok = esperado is None
    else:
        res = evaluar(entradas.exceso, entradas.amplitud)
        exceso, amplitud = entradas.exceso, entradas.amplitud
        prioridad, categoria = res.prioridad, res.categoria
        print(f"Exceso={exceso:.2f} %  Amplitud={amplitud:.2f} %")
        print(f"mu_exceso   : {res.mu_exceso}")
        print(f"mu_amplitud : {res.mu_amplitud}")
        for r in res.reglas:
            print(f"  regla {r.exceso}-{r.amplitud}: w={r.w:.3f}, z={r.z}")
        print(f"  suma(w*z)={res.numerador:.3f}  suma(w)={res.denominador:.3f}")
        print(f"Prioridad = {prioridad:.2f} ({categoria})")
        ok = (esperado is not None and cerca(exceso, esperado[0])
              and cerca(amplitud, esperado[1])
              and cerca(prioridad, esperado[2]))

    # --- Subsistema 2: recomendaciones CFE (independiente) ------------
    print("Recomendaciones:")
    recs = evaluar_reglas(hechos)
    if not recs:
        print("  (ninguna aplica)")
    for r in recs:
        if r.estado == "activada":
            print(f"  [{r.id}] ACTIVADA (grado {r.grado:.2f}): "
                  f"{r.accion} Fuente: {r.fuente}")
        else:
            print(f"  [{r.id}] PENDIENTE: confirma -> "
                  f"{' / '.join(r.por_confirmar)}")

    print(f"Resultado esperado vs obtenido: {'OK' if ok else 'DIFERENCIA'}")
    filas.append({
        "caso": cid, "P10": p10, "P50": p50, "P90": p90,
        "referencia": ref, "exceso_%": exceso, "amplitud_%": amplitud,
        "prioridad": prioridad, "categoria": categoria,
        "prioridad_esperada": esperado[2] if esperado else None,
        "reglas_cfe": "; ".join(
            f"{r.id}:{r.estado}" for r in recs),
        "ok": ok,
    })

tabla = pd.DataFrame(filas)
num = tabla.select_dtypes("number").columns
tabla[num] = tabla[num].round(3)
print("\n", tabla.to_string(index=False))
tabla.to_csv("reportes/resultados_controladas.csv", index=False)