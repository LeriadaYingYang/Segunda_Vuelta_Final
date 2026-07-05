from services.agentes.agente_alumnos import resolver_alumno
from services.agentes.agente_profesores import resolver_profesor
from services.consultas.consultas_asistencia import (
    asistencia_alumno_por_dni,
    asistencia_detalle_alumno_por_dni,
    asistencia_profesor_por_dni,
    asistencia_detalle_profesor_por_dni,
)


def ejecutar(intent, sesion):
    accion = intent.get("accion")
    mes = intent.get("mes")

    if accion == "alumno_asistencia":
        dni, alumno = resolver_alumno(intent, sesion)

        if not dni:
            return None

        return {
            "alumno": alumno,
            "resumen_asistencia": asistencia_alumno_por_dni(dni),
            "detalle_asistencia": asistencia_detalle_alumno_por_dni(dni, mes)
        }

    if accion == "profesor_asistencia":
        dni, profesor = resolver_profesor(intent, sesion)

        if not dni:
            return None

        return {
            "profesor": profesor,
            "resumen_asistencia": asistencia_profesor_por_dni(dni),
            "detalle_asistencia": asistencia_detalle_profesor_por_dni(dni, mes),
            "regla": "Usar teaching_hours guardado en la base de datos. No recalcular con hora de ingreso y salida."
        }

    return None