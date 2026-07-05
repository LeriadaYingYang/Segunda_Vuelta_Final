from services.consultas.consultas_alumnos import (
    buscar_alumno_por_dni,
    buscar_alumnos_por_nombre,
    estado_general_alumno,
)


def resolver_alumno(intent, sesion):
    dni = intent.get("dni")
    nombre = intent.get("nombre")
    referencia = intent.get("referencia")

    if dni:
        alumno = buscar_alumno_por_dni(dni)
        return dni, alumno

    if nombre:
        alumnos = buscar_alumnos_por_nombre(nombre)
        if alumnos:
            alumno = alumnos[0]
            return alumno.get("dni"), alumno

    if referencia == "ultimo":
        alumno = sesion.get("ultimo_alumno") or sesion.get("ultimo_usuario")
        if alumno:
            return alumno.get("dni"), alumno

    return None, None


def ejecutar(intent, sesion):
    accion = intent.get("accion")

    if accion == "alumno_buscar":
        dni, alumno = resolver_alumno(intent, sesion)
        return alumno

    if accion == "alumno_estado_general":
        dni, alumno = resolver_alumno(intent, sesion)

        if not dni:
            return None

        return {
            "alumno": alumno,
            "estado_general": estado_general_alumno(dni)
        }

    return None