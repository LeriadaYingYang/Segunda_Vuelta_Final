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
        if nombre:
            alumnos = buscar_alumnos_por_nombre(nombre)

            if not alumnos:
                return None, {
                    "sin_resultados": True,
                    "tipo": "alumno",
                    "mensaje": f"No encontré alumnos registrados con el nombre {nombre}."
                }

        if len(alumnos) == 1:
            alumno = alumnos[0]
            return alumno.get("dni"), alumno

        return None, {
            "requiere_seleccion": True,
            "tipo": "alumno",
            "opciones": alumnos,
            "intent_original": intent,
            "mensaje": f"Encontré varios alumnos con el nombre {nombre}."
        }

    if referencia == "ultimo":
        alumno = sesion.get("ultimo_alumno") or sesion.get("ultimo_usuario")
        if alumno:
            return alumno.get("dni"), alumno

    return None, None


def ejecutar(intent, sesion):
    accion = intent.get("accion")

    if accion == "alumno_buscar":
        dni, alumno = resolver_alumno(intent, sesion)

        if isinstance(alumno, dict) and alumno.get("requiere_seleccion"):
            return alumno

        return alumno

    if accion == "alumno_estado_general":
        dni, alumno = resolver_alumno(intent, sesion)

        if isinstance(alumno, dict) and alumno.get("requiere_seleccion"):
            alumno["accion_original"] = accion
            return alumno

        if isinstance(alumno, dict) and alumno.get("sin_resultados"):
            return alumno

        if not dni:
            return None

        return {
            "alumno": alumno,
            "estado_general": estado_general_alumno(dni)
        }

    return None