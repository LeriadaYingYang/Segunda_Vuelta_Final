from services.agentes.agente_alumnos import resolver_alumno
from services.agentes.agente_profesores import resolver_profesor
from services.consultas.consultas_horarios import (
    horarios_alumno_por_dni,
    horarios_profesor_por_dni,
)


def ejecutar(intent, sesion):
    accion = intent.get("accion")

    if accion == "alumno_horarios":
        dni, alumno = resolver_alumno(intent, sesion)

        if not dni:
            return None

        return {
            "alumno": alumno,
            "horarios": horarios_alumno_por_dni(dni)
        }

    if accion == "profesor_horarios":
        dni, profesor = resolver_profesor(intent, sesion)

        if not dni:
            return None

        return {
            "profesor": profesor,
            "horarios": horarios_profesor_por_dni(dni)
        }

    return None