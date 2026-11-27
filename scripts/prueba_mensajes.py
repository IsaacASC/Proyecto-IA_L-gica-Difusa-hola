from src.pronostico import Pronostico
from src.referencia import calcular_entradas
from src.difuso import evaluar
from src.recomendaciones import evaluar_reglas
from src.mensajes import redactar

HECHOS_C2 = {"ac_encendido": True, "ac_temperatura": 21,
             "habitacion_ocupada": True, "luces_encendidas": False,
             "cargador_conectado": False}
HECHOS_C4 = {**HECHOS_C2, "ac_temperatura": None}

p, ref = Pronostico(96, 120, 144), 80
e = calcular_entradas(p.p10, p.p50, p.p90, ref)
res = evaluar(e.exceso, e.amplitud)

for nombre, hechos in [("C2", HECHOS_C2), ("C4", HECHOS_C4)]:
    print(f"\n######## {nombre} ########")
    print(redactar(p, ref, res, evaluar_reglas(hechos)))

print("\n######## C5 ########")
print(redactar(p, None, None, evaluar_reglas(HECHOS_C2)))