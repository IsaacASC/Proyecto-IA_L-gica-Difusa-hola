from dataclasses import dataclass, field

# Orden de categorías para desempates (criterio del equipo)
ORDEN_EQUIPO = {"aire_acondicionado": 0, "iluminacion": 1, "electronicos": 2}

T_CFE_BAJO = 20.0   # CFE, Somos más que ahorro p. 60: por debajo de 20 °C
T_CFE_OPTIMO = 24.0  # CFE, p. 60: temperatura óptima desde 24 °C


def mu_temperatura_baja(t_c):
    """Rampa lineal: 1 si T<=20, 0 si T>=24. La forma lineal es del equipo."""
    if t_c <= T_CFE_BAJO:
        return 1.0
    if t_c >= T_CFE_OPTIMO:
        return 0.0
    return (T_CFE_OPTIMO - t_c) / (T_CFE_OPTIMO - T_CFE_BAJO)


# --- Definición de reglas (cada condición devuelve grado o None) ------
# Una condición recibe el diccionario de hechos y devuelve:
#   grado en [0, 1] si el dato necesario es conocido, o None si falta.

def _bool(clave, esperado=True):
    def cond(h):
        v = h.get(clave)
        if v is None:
            return None
        return 1.0 if v == esperado else 0.0
    return cond


def _temp_baja(h):
    t = h.get("ac_temperatura")
    return None if t is None else mu_temperatura_baja(t)


REGLAS = [
    {
        "id": "R1",
        "equipo": "aire_acondicionado",
        "entradas": {"ac_encendido": "¿Está encendido el aire acondicionado?",
                     "ac_temperatura": "¿A qué temperatura (°C) está ajustado?"},
        "condiciones": [_bool("ac_encendido", True), _temp_baja],
        "accion": "Sube el ajuste del aire acondicionado a 24–26 °C.",
        "fuente": "CFE, Somos más que ahorro, p. 60",
        "origen_umbrales": "20 °C y 24 °C de la CFE; rampa lineal del equipo",
    },
    {
        "id": "R2",
        "equipo": "aire_acondicionado",
        "entradas": {"ac_encendido": "¿Está encendido el aire acondicionado?",
                     "habitacion_ocupada": "¿Hay alguien en la habitación?"},
        "condiciones": [_bool("ac_encendido", True),
                        _bool("habitacion_ocupada", False)],
        "accion": "Apaga el aire acondicionado al salir de la habitación.",
        "fuente": "CFE, Somos más que ahorro, p. 61",
        "origen_umbrales": "Sin umbrales numéricos; condición booleana del equipo",
    },
    {
        "id": "R4",
        "equipo": "iluminacion",
        "entradas": {"luces_encendidas": "¿Hay luces encendidas?",
                     "habitacion_ocupada": "¿Hay alguien en la habitación?"},
        "condiciones": [_bool("luces_encendidas", True),
                        _bool("habitacion_ocupada", False)],
        "accion": "Apaga las luces al salir de una habitación vacía.",
        "fuente": "CFE, Somos más que ahorro, p. 62; "
                  "¡Y se hizo la luz!, p. 110",
        "origen_umbrales": "Sin umbrales numéricos; condición booleana del equipo",
    },
    {
        "id": "R5",
        "equipo": "electronicos",
        "entradas": {"cargador_conectado": "¿Hay un cargador conectado?",
                     "equipo_cargado": "¿El equipo ya terminó de cargar?"},
        "condiciones": [_bool("cargador_conectado", True),
                        _bool("equipo_cargado", True)],
        "accion": "Desconecta el cargador una vez cargado el equipo.",
        "fuente": "CFE, Somos más que ahorro, p. 58; "
                  "¡Y se hizo la luz!, p. 111",
        "origen_umbrales": "Sin umbrales numéricos; condición booleana del equipo",
    },
]


@dataclass
class ResultadoRegla:
    id: str
    equipo: str
    estado: str                 # "activada" | "no_aplica" | "pendiente"
    grado: float
    accion: str
    fuente: str
    por_confirmar: list = field(default_factory=list)


def _claves_condiciones(regla):
    """Claves de hechos, en el mismo orden que las condiciones."""
    return list(regla["entradas"].keys())


def evaluar_regla(regla, hechos):
    grados = [c(hechos) for c in regla["condiciones"]]

    # 1) Alguna condición conocida y falsa -> no aplica
    if any(g is not None and g == 0.0 for g in grados):
        return ResultadoRegla(regla["id"], regla["equipo"], "no_aplica",
                              0.0, regla["accion"], regla["fuente"])

    # 2) Falta algún dato -> pendiente
    if any(g is None for g in grados):
        faltan = [pregunta for clave, pregunta in regla["entradas"].items()
                  if hechos.get(clave) is None]
        return ResultadoRegla(regla["id"], regla["equipo"], "pendiente",
                              0.0, regla["accion"], regla["fuente"], faltan)

    # 3) Todo conocido y grado > 0 -> activada (AND = mínimo)
    return ResultadoRegla(regla["id"], regla["equipo"], "activada",
                          min(grados), regla["accion"], regla["fuente"])


def evaluar_reglas(hechos):
    return ordenar([evaluar_regla(r, hechos) for r in REGLAS])


def ordenar(resultados):
    activadas = [r for r in resultados if r.estado == "activada"]
    pendientes = [r for r in resultados if r.estado == "pendiente"]
    activadas.sort(key=lambda r: (-r.grado, ORDEN_EQUIPO[r.equipo], r.id))
    pendientes.sort(key=lambda r: (ORDEN_EQUIPO[r.equipo], r.id))
    return activadas + pendientes   # las "no_aplica" no se muestran