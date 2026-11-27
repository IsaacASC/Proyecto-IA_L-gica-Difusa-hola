LONGITUD_CONTEXTO = 144
DIAS_REFERENCIA = 14
CUANTILES = [0.1, 0.5, 0.9]
MODELO_ID = "amazon/chronos-bolt-tiny"

# Puntos de corte de las funciones de pertenencia
EXCESO_CORTES = {"bajo_fin": 10, "medio_pico": 35, "alto_ini": 60}
AMPLITUD_CORTES = {"estrecha_fin": 30, "media_pico": 70, "amplia_ini": 110}

# Matriz de Sugeno: filas = exceso, columnas = amplitud
MATRIZ_SUGENO = [[5, 15, 30], [35, 45, 60], [65, 80, 95]]
CORTES_PRIORIDAD = (35, 65)   # baja < 35 <= media < 65 <= alta