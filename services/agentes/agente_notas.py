from services.agentes.agente_alumnos import resolver_alumno
from services.consultas.consultas_notas import (
    notas_alumno_por_dni,
    estado_notas_alumno_por_dni,
    resumen_notas_modulos,
)


def ejecutar(intent, sesion):
    accion = intent.get("accion")

    if accion == "alumno_notas":
        dni, alumno = resolver_alumno(intent, sesion)

        if not dni:
            return None

        return {
            "alumno": alumno,
            "estado_notas": estado_notas_alumno_por_dni(dni),
            "detalle_notas": notas_alumno_por_dni(dni)
        }

    if accion == "resumen_notas":
        return resumen_notas_modulos()

    return None