from services.consultas.consultas_profesores import (
    buscar_profesor_por_dni,
    buscar_profesores_por_nombre,
    cantidad_profesores,
    profesores_por_salon,
    profesores_por_modulo,
    modulos_profesor_por_dni,
)


def resolver_profesor(intent, sesion):
    dni = intent.get("dni")
    nombre = intent.get("nombre")
    referencia = intent.get("referencia")

    if dni:
        profesor = buscar_profesor_por_dni(dni)
        return dni, profesor

    if nombre:
        profesores = buscar_profesores_por_nombre(nombre)
        if profesores:
            profesor = profesores[0]
            return profesor.get("dni"), profesor

    if referencia == "ultimo":
        profesor = sesion.get("ultimo_profesor") or sesion.get("ultimo_usuario")
        if profesor:
            return profesor.get("dni"), profesor

    return None, None


def ejecutar(intent, sesion):
    accion = intent.get("accion")
    nombre = intent.get("nombre")

    if accion == "profesor_buscar":
        dni, profesor = resolver_profesor(intent, sesion)
        return profesor

    if accion == "profesor_cantidad":
        return cantidad_profesores()

    if accion == "profesor_por_salon":
        if not nombre:
            return None

        return {
            "salon_buscado": nombre,
            "profesores": profesores_por_salon(nombre)
        }

    if accion == "profesor_por_modulo":
        if not nombre:
            return None

        return {
            "modulo_buscado": nombre,
            "profesores": profesores_por_modulo(nombre)
        }

    if accion == "profesor_modulos":
        dni, profesor = resolver_profesor(intent, sesion)

        if not dni:
            return None

        return {
            "profesor": profesor,
            "modulos": modulos_profesor_por_dni(dni)
        }

    return None