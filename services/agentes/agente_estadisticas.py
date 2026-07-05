from services.consultas.consultas_dashboard import resumen_director
from services.consultas.consultas_pagos import resumen_pagos
from services.consultas.consultas_notas import resumen_notas_modulos


def ejecutar(intent, sesion):
    accion = intent.get("accion")

    if accion == "resumen_director":
        return resumen_director()

    if accion == "resumen_pagos":
        return resumen_pagos()

    if accion == "resumen_notas":
        return resumen_notas_modulos()

    return None