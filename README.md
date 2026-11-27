# Diagnóstico del consumo electrico con lógica difusa

Proyecto A · Inteligencia Artificial · Tecnológico Nacional de México, Campus Culiacán

Aplicación local que pronostica con **Chronos-Bolt Tiny** el consumo electrico agregado de los siguientes 10 minutos, lo compara con el consumo habitual, calcula una **prioridad de revisión (0 a 100)** con un sistema difuso de Sugeno de orden cero y entrega **recomendaciones de ahorro** respaldadas por publicaciones de la CFE.

Integrantes: Isaac Abdiel Santiago Contreras, Alexis Samano Machado

## Datos y modelo

| Recurso                              | Enlace                                                                                  |
| ------------------------------------ | --------------------------------------------------------------------------------------- |
| Modelo                               | https://huggingface.co/amazon/chronos-bolt-tiny                                         |
| Dataset (Hugging Face)               | https://huggingface.co/datasets/hoangbang/smart-home-energy-prediction?library=datasets |
| Ficha del dataset original (UCI)     | https://archive.ics.uci.edu/dataset/374/appliances-energy-prediction                    |
| CFE · *Somos más que ahorro*         | https://app.cfe.mx/Libros/LIBRO_Somos_mas_que_ahorro.pdf                                |
| CFE · *¡Y se hizo la luz!*           | https://app.cfe.mx/Libros/LIBRO_se_hizo_la_luz.pdf                                      |

Se usan las columnas `date` y `Appliances` (Wh por intervalo de 10 minutos) de la partición `train`.

## Requisitos

- Python 3.10 a 3.12
- Conexion a internet solo para la primera vez (descarga del modelo y del dataset); despues todo puede correr local

## Instalacion

Desde la raiz del proyecto, ejecutar en PowerShell:

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Descarga de datos

Dirigirse a `scripts/descargar_datos.py`, ahí se encuentra el identificador del dataset en Hugging Face, ejecutar:

```
py -m scripts.descargar_datos
```

Esto guarda `data/appliances_train.csv` con las columnas `date` y `Appliances`.

## Ejecución

Todos los comandos se corren **desde la raíz del proyecto** y con la forma `py -m`, para que Python encuentre los módulos.

| Qué                                   | Comando                         |
| ------------------------------------- | ------------------------------- |
| Aplicación interactiva                | `py -m main`                    |
| Pruebas históricas H1 a H3            | `py -m scripts.run_historicas`  |
| Pruebas controladas C1 a C6           | `py -m scripts.run_controladas` |
| Prueba de los mensajes                | `py -m scripts.prueba_mensajes` |
| Gráficas de funciones de pertenencia  | `py -m src.graficas`            |
| Pruebas automáticas                   | `python -m pytest tests -v`     |

La primera ejecucion de cualquier script que use Chronos descarga el modelo y puede tardar.

### Uso de `main.py`

1. Escribe la última lectura disponible con formato `AAAA-MM-DD HH:MM` (por ejemplo `2016-04-15 18:40`).
2. La aplicación valida que existan 144 lecturas consecutivas, pronostica, calcula la referencia y la prioridad.
3. Responde las preguntas sobre tus aparatos con `s`, `n` o `no sé`.
4. Se muestra el consumo esperado, su comparación con el habitual, las reglas difusas activadas, la prioridad y las recomendaciones con su fuente.

Si no hay historial suficiente o falta la referencia, la aplicación lo indica; las recomendaciones siguen funcionando porque dependen de lo que reporta el usuario.

## Estructura

```
proyecto_a/
├── config.py            # constantes y criterios del equipo (cortes, matriz de Sugeno)
├── main.py              # aplicación de línea de comandos
├── requirements.txt
├── data/                # CSV descargado (no lo subimos al repositorio)
├── reportes/            # gráficas y resultados de ejecución
├── src/
│   ├── datos.py         # carga, continuidad de 144 lecturas, cortes válidos
│   ├── pronostico.py    # Chronos-Bolt Tiny: P10, P50, P90
│   ├── referencia.py    # mediana de 14 días, exceso y amplitud
│   ├── difuso.py        # funciones de pertenencia y Sugeno con traza
│   ├── recomendaciones.py  # reglas CFE, hechos sí/no/desconocido, orden
│   ├── mensajes.py      # redacción de los mensajes
│   └── graficas.py      # figuras de las funciones de pertenencia
├── scripts/             # descarga de datos y pruebas H1 a H3 y C1 a C6
└── tests/               # pruebas automáticas con pytest
```

## Resumen del diseño

- **Entradas del sistema difuso:** exceso (%) = máx(0, (P50 − ref) / ref × 100) y amplitud relativa (%) = (P90 − P10) / ref × 100.
- **Funciones de pertenencia:** tres términos por entrada (bajo, medio, alto; estrecha, media, amplia).
- **Inferencia:** 9 reglas de Sugeno de orden cero, AND con el mínimo y salida con promedio ponderado.
- **Escala:** 0 a < 35 baja, 35 a < 65 media, 65 a 100 alta.
- **Recomendaciones CFE:** R1 (temperatura del A/C, activación gradual con rampa de 20 a 24 °C), R2 (A/C en habitación vacía), R4 (luces en habitación vacía) y R5 (cargador conectado con equipo cargado). Cada hecho puede ser sí, no o desconocido; un dato faltante deja la regla pendiente y se indica qué confirmar.

Los cortes, las constantes y el orden de las recomendaciones son criterios del equipo y se justifican en el reporte. Los umbrales de 20 °C y 24 °C provienen de la CFE.

## Limitaciones

- El consumo es agregado de toda la casa: no se atribuye a un aparato sin mediciones individuales.
- `main.py` toma las lecturas del CSV histórico como si fueran en vivo; una aplicación real recibiría las lecturas de un medidor.
- Las pruebas históricas son tres casos y sirven como evidencia ilustrativa, no como evaluación estadística.
