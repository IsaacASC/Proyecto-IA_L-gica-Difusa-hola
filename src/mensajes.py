def _linea_pronostico(p, ref):
    texto = (f"Consumo esperado en los próximos 10 min: {p.p50:.0f} Wh "
             f"(rango probable {p.p10:.0f}–{p.p90:.0f} Wh).")
    if ref is None or ref == 0:
        return texto + ("\nNo hay consumo habitual de referencia para esta "
                        "franja, así que no se puede calcular la prioridad.")
    dif = (p.p50 - ref) / ref * 100
    if dif > 0.5:
        comp = f"{dif:.0f} % por encima de lo habitual"
    elif dif < -0.5:
        comp = f"{abs(dif):.0f} % por debajo de lo habitual"
    else:
        comp = "igual a lo habitual"
    return texto + f"\nConsumo habitual en esa franja: {ref:.0f} Wh ({comp})."


def _bloque_prioridad(res):
    if res is None:
        return "Prioridad de revisión: sin calcular."
    reglas = "; ".join(f"{r.exceso}-{r.amplitud} (fuerza {r.w:.2f})"
                       for r in res.reglas)
    return (f"Prioridad de revisión: {res.prioridad:.0f}/100 "
            f"({res.categoria.upper()}).\n"
            f"Exceso {res.exceso:.0f} %, amplitud {res.amplitud:.0f} %.\n"
            f"Reglas difusas activadas: {reglas}.")


def _bloque_recomendaciones(recs):
    if not recs:
        return "Recomendaciones de ahorro: ninguna aplica con los datos dados."
    lineas = ["Recomendaciones de ahorro:"]
    for r in recs:
        if r.estado == "activada":
            lineas.append(f"  [{r.id}] (grado {r.grado:.2f}) {r.accion}\n"
                          f"        Fuente: {r.fuente}")
        else:
            lineas.append(f"  [{r.id}] Para evaluarla, confirma: "
                          f"{' / '.join(r.por_confirmar)}")
    return "\n".join(lineas)


def redactar(pronostico, referencia, resultado_difuso, recomendaciones):
    return "\n\n".join([
        _linea_pronostico(pronostico, referencia),
        _bloque_prioridad(resultado_difuso),
        _bloque_recomendaciones(recomendaciones),
        "Nota: el consumo es agregado de toda la casa; no se atribuye a un "
        "aparato específico sin mediciones individuales.",
    ])