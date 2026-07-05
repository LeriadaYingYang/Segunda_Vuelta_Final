from services.agentes import agente_alumnos
from services.agentes import agente_profesores
from services.agentes import agente_carreras
from services.agentes import agente_salones
from services.agentes import agente_plantillas
from services.agentes import agente_notas
from services.agentes import agente_pagos
from services.agentes import agente_asistencia
from services.agentes import agente_estadisticas
from services.agentes import agente_horarios


AGENTES = {
    "alumno": agente_alumnos,
    "profesor": agente_profesores,
    "carrera": agente_carreras,
    "salon": agente_salones,
    "plantilla": agente_plantillas,
    "nota": agente_notas,
    "pago": agente_pagos,
    "asistencia": agente_asistencia,
    "estadistica": agente_estadisticas,
    "horario": agente_horarios,
}


def obtener_entidad_desde_accion(accion):
    if not accion:
        return None

    if accion in ["resumen_director", "resumen_pagos", "resumen_notas"]:
        return "estadistica"

    if accion in ["alumno_pagos"]:
        return "pago"

    if accion in ["alumno_notas"]:
        return "nota"

    if accion in ["alumno_asistencia", "profesor_asistencia"]:
        return "asistencia"

    if accion in ["alumno_horarios", "profesor_horarios"]:
        return "horario"

    if accion.startswith("alumno_"):
        return "alumno"

    if accion.startswith("profesor_"):
        return "profesor"

    if accion.startswith("carrera_"):
        return "carrera"

    if accion.startswith("salon_"):
        return "salon"

    if accion.startswith("plantilla_"):
        return "plantilla"

    return None


def ejecutar_accion_interpretada(intent, sesion):
    if not intent:
        return None

    if intent.get("bloqueado"):
        return {
            "bloqueado": True,
            "motivo": intent.get("motivo") or "Acción no permitida por seguridad."
        }

    accion = intent.get("accion")

    # IMPORTANTE:
    # La entidad debe salir primero de la acción.
    # Así evitamos que "alumno_notas" se vaya al agente_alumnos..
    entidad = obtener_entidad_desde_accion(accion)

    if not entidad:
        entidad = intent.get("entidad")

    agente = AGENTES.get(entidad)

    if not agente:
        return None

    return agente.ejecutar(intent, sesion)