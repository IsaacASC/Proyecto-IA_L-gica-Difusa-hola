import pandas as pd

from src.datos import (cargar_historico, obtener_contexto,
                       hay_contexto_continuo, hay_referencia_completa, PASO)
from src.pronostico import cargar_modelo, pronosticar
from src.referencia import calcular_referencia, calcular_entradas
from src.difuso import evaluar
from src.recomendaciones import evaluar_reglas, REGLAS
from src.mensajes import redactar

RUTA_CSV = "data/appliances_train.csv"


def preguntar_si_no(pregunta):
    """Devuelve True, False o None (desconocido)."""
    while True:
        r = input(f"{pregunta} (s/n/no sé): ").strip().lower()
        if r in ("s", "si", "sí"):
            return True
        if r in ("n", "no"):
            return False
        if r in ("no sé", "no se", "ns", ""):
            return None
        print("  Responde s, n o 'no sé'.")


def preguntar_temperatura(pregunta):
    while True:
        r = input(f"{pregunta} (número en °C, o 'no sé'): ").strip().lower()
        if r in ("no sé", "no se", "ns", ""):
            return None
        try:
            return float(r.replace(",", "."))
        except ValueError:
            print("  Escribe un número o 'no sé'.")


# clave -> (clave de la que depende, valor que debe tener para preguntar)
DEPENDENCIAS = {
    "ac_temperatura": ("ac_encendido", True),
    "equipo_cargado": ("cargador_conectado", True),
}


def recolectar_hechos():
    """Pregunta cada hecho una sola vez; omite los que no tienen sentido."""
    preguntas = {}
    for regla in REGLAS:
        preguntas.update(regla["entradas"])

    hechos = {}
    for clave, texto in preguntas.items():
        if clave in DEPENDENCIAS:
            padre, valor = DEPENDENCIAS[clave]
            if hechos.get(padre) is False:
                continue            # el padre ya hace irrelevante la pregunta
        if clave == "ac_temperatura":
            hechos[clave] = preguntar_temperatura(texto)
        else:
            hechos[clave] = preguntar_si_no(texto)
    return hechos


def main():
    serie = cargar_historico(RUTA_CSV)
    print("Datos cargados:", serie.index.min(), "->", serie.index.max())

    corte = pd.Timestamp(input("Última lectura disponible "
                               "(AAAA-MM-DD HH:MM): ").strip())
    objetivo = corte + PASO

    pron = res = None
    ref = None
    if not hay_contexto_continuo(serie, corte):
        print("\nHistorial insuficiente: no hay 144 lecturas consecutivas "
              "hasta ese corte. No se puede pronosticar.")
    else:
        print("\nCargando modelo y pronosticando...")
        modelo = cargar_modelo()
        pron = pronosticar(modelo, obtener_contexto(serie, corte))
        ref = calcular_referencia(serie, objetivo)
        entradas = calcular_entradas(pron.p10, pron.p50, pron.p90, ref)
        if entradas is not None:
            res = evaluar(entradas.exceso, entradas.amplitud)

    print("\nAhora cuéntame sobre tus aparatos "
          "(responde 'no sé' si no estás seguro):\n")
    recs = evaluar_reglas(recolectar_hechos())

    print("\n" + "=" * 60)
    if pron is not None:
        print(redactar(pron, ref, res, recs))
    else:
        # Sin pronóstico, las recomendaciones siguen funcionando
        from src.mensajes import _bloque_recomendaciones
        print(_bloque_recomendaciones(recs))


if __name__ == "__main__":
    main()