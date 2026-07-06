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

        if not profesor:
            return None, {
                "sin_resultados": True,
                "tipo": "profesor",
                "mensaje": f"No encontré un profesor registrado con el DNI {dni}."
            }

        return dni, profesor

    if nombre:
        profesores = buscar_profesores_por_nombre(nombre)

        if not profesores:
            return None, {
                "sin_resultados": True,
                "tipo": "profesor",
                "mensaje": f"No encontré profesores registrados con el nombre {nombre}."
            }

        if len(profesores) == 1:
            profesor = profesores[0]
            return profesor.get("dni"), profesor

        return None, {
            "requiere_seleccion": True,
            "tipo": "profesor",
            "opciones": profesores,
            "intent_original": intent,
            "mensaje": f"Encontré varios profesores con el nombre {nombre}."
        }

    if referencia == "ultimo":
        profesor = sesion.get("ultimo_profesor") or sesion.get("ultimo_usuario")

        if profesor and profesor.get("role") == "profesor":
            return profesor.get("dni"), profesor

        return None, {
            "sin_resultados": True,
            "tipo": "profesor",
            "mensaje": "No tengo un profesor seleccionado en la conversación. Indica el DNI o nombre del profesor."
        }

    return None, None


def ejecutar(intent, sesion):
    accion = intent.get("accion")
    nombre = intent.get("nombre")

    if accion == "profesor_buscar":
        dni, profesor = resolver_profesor(intent, sesion)

        if isinstance(profesor, dict) and profesor.get("requiere_seleccion"):
            return profesor

        if isinstance(profesor, dict) and profesor.get("sin_resultados"):
            return profesor

        return profesor

    if accion == "profesor_cantidad":
        return cantidad_profesores()

    if accion == "profesor_por_salon":
        if not nombre:
            return {
                "sin_resultados": True,
                "tipo": "salon",
                "mensaje": "Indica el nombre del salón para buscar el profesor asignado."
            }

        profesores = profesores_por_salon(nombre)

        if not profesores:
            return {
                "sin_resultados": True,
                "tipo": "profesor",
                "mensaje": f"No encontré profesores asignados al salón {nombre}."
            }

        return {
            "salon_buscado": nombre,
            "profesores": profesores
        }

    if accion == "profesor_por_modulo":
        if not nombre:
            return {
                "sin_resultados": True,
                "tipo": "modulo",
                "mensaje": "Indica el nombre del módulo para buscar el profesor asignado."
            }

        profesores = profesores_por_modulo(nombre)

        if not profesores:
            return {
                "sin_resultados": True,
                "tipo": "profesor",
                "mensaje": f"No encontré profesores asignados al módulo {nombre}."
            }

        return {
            "modulo_buscado": nombre,
            "profesores": profesores
        }

    if accion == "profesor_modulos":
        dni, profesor = resolver_profesor(intent, sesion)

        if isinstance(profesor, dict) and profesor.get("requiere_seleccion"):
            profesor["accion_original"] = accion
            return profesor

        if isinstance(profesor, dict) and profesor.get("sin_resultados"):
            return profesor

        if not dni:
            return {
                "sin_resultados": True,
                "tipo": "profesor",
                "mensaje": "Para consultar los módulos necesito el DNI o nombre del profesor."
            }

        modulos = modulos_profesor_por_dni(dni)

        if not modulos:
            return {
                "profesor": profesor,
                "modulos": [],
                "mensaje": "El profesor existe, pero no tiene módulos asignados actualmente."
            }

        return {
            "profesor": profesor,
            "modulos": modulos
        }

    return None