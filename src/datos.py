import pandas as pd

from config import LONGITUD_CONTEXTO, DIAS_REFERENCIA

PASO = pd.Timedelta(minutes=10)


def cargar_historico(ruta):
    """Serie de Appliances (Wh) indexada por fecha, ordenada y sin duplicados."""
    df = pd.read_csv(ruta, usecols=["date", "Appliances"])
    df["date"] = pd.to_datetime(df["date"])   # ajusta format= si hace falta
    df = df.sort_values("date").drop_duplicates("date")
    return df.set_index("date")["Appliances"]


def _indice_contexto(t_corte):
    return pd.date_range(end=t_corte, periods=LONGITUD_CONTEXTO, freq="10min")


def hay_contexto_continuo(serie, t_corte):
    """144 lecturas consecutivas (cada 10 min exactos) que terminan en t_corte."""
    return bool(_indice_contexto(t_corte).isin(serie.index).all())


def obtener_contexto(serie, t_corte):
    """Arreglo con las 144 lecturas; solo llamar si hay_contexto_continuo."""
    return serie.reindex(_indice_contexto(t_corte)).to_numpy(dtype=float)


def _fechas_referencia(t_objetivo):
    return [t_objetivo - pd.Timedelta(days=k)
            for k in range(1, DIAS_REFERENCIA + 1)]


def hay_referencia_completa(serie, t_objetivo):
    """Lectura de la misma franja en cada uno de los 14 días previos."""
    return all(f in serie.index for f in _fechas_referencia(t_objetivo))


def siguiente_corte_valido(serie, t_corte, requerir_real=True):
    """Primer corte >= t_corte que cumple continuidad y referencia.

    Devuelve (corte, hubo_cambio) o (None, True) si no existe ninguno.
    requerir_real=True exige que exista la lectura del intervalo objetivo
    (necesaria en las pruebas históricas para calcular el error).
    """
    t = pd.Timestamp(t_corte)
    while t <= serie.index.max():
        objetivo = t + PASO
        if (hay_contexto_continuo(serie, t)
                and hay_referencia_completa(serie, objetivo)
                and (not requerir_real or objetivo in serie.index)):
            return t, t != pd.Timestamp(t_corte)
        t += PASO
    return None, True