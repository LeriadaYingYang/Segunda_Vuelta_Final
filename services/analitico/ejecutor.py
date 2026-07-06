from services.consultas.consultas_profesores import buscar_profesores_por_nombre

from services.analitico.consultas_analiticas import (
    buscar_salones_por_nombre,
    buscar_modulos_por_nombre,

    cantidad_alumnos_por_salon_id,
    profesores_por_salon_id,
    resumen_plantilla_estudio_por_salon_id,
    detalle_plantilla_estudio_por_salon_id,
    modulos_por_salon_id,

    aprobados_reprobados_por_modulo_id,
    aprobados_reprobados_por_profesor_dni,
    alumnos_por_modulo_id,

    detalle_profesores,
    detalle_alumnos,
    alumnos_por_carrera,
    profesores_por_carrera,
    cantidad_alumnos_general,
    cantidad_profesores_general,
    alumnos_con_deuda,
    buscar_alumnos_financiero_por_nombre,
    deuda_alumno_por_dni,
    pagos_alumno_por_dni,
    deudas_por_carrera,
    deudas_por_modulo_id,
    resumen_pagos_general,
)

from services.analitico.guia_director import obtener_guia_operativa


def respuesta_aclaracion(mensaje):
    return {
        "requiere_aclaracion": True,
        "mensaje": mensaje
    }


def respuesta_opciones(tipo, opciones, plan, mensaje):
    return {
        "requiere_seleccion": True,
        "tipo": tipo,
        "opciones": opciones,
        "intent_original": {
            "accion": "plan_analitico",
            "plan": plan
        },
        "mensaje": mensaje
    }


def respuesta_sin_resultados(mensaje):
    return {
        "sin_resultados": True,
        "mensaje": mensaje
    }


def resolver_unico(tipo, coincidencias, plan, mensaje_varios):
    if not coincidencias:
        return None

    if len(coincidencias) == 1:
        return coincidencias[0]

    return respuesta_opciones(tipo, coincidencias, plan, mensaje_varios)


def ejecutar_plan_analitico(plan, sesion):
    if plan.get("requiere_aclaracion"):
        return respuesta_aclaracion(
            plan.get("pregunta_aclaracion") or "Necesito un dato adicional para continuar."
        )

    dominio = plan.get("dominio")
    operacion = plan.get("operacion")
    entidades = plan.get("entidades") or {}

    if dominio == "guia":
        return obtener_guia_operativa(operacion)

    if dominio == "general" and operacion in ["orientacion", "resumen_director"]:
        return {
            "usar_flujo_anterior": True
        }

    # =========================
    # USUARIOS
    # =========================

    if dominio == "usuarios" and operacion == "detalle_profesores":
        profesores = detalle_profesores()

        if not profesores:
            return respuesta_sin_resultados(
                "No encontré profesores registrados en el sistema."
            )

        return {
            "tipo_reporte": "detalle_profesores",
            "total": len(profesores),
            "profesores": profesores
        }

    if dominio == "usuarios" and operacion == "detalle_alumnos":
        alumnos = detalle_alumnos()

        if not alumnos:
            return respuesta_sin_resultados(
                "No encontré alumnos registrados en el sistema."
            )

        return {
            "tipo_reporte": "detalle_alumnos",
            "total": len(alumnos),
            "alumnos": alumnos
        }

    if dominio == "usuarios" and operacion == "alumnos_por_carrera":
        nombre_carrera = entidades.get("carrera")

        if not nombre_carrera:
            return respuesta_aclaracion(
                "Indica el nombre de la carrera para consultar sus alumnos."
            )

        alumnos = alumnos_por_carrera(nombre_carrera)

        if not alumnos:
            return respuesta_sin_resultados(
                f"No encontré alumnos matriculados en la carrera {nombre_carrera}."
            )

        return {
            "tipo_reporte": "alumnos_por_carrera",
            "carrera_buscada": nombre_carrera,
            "total": len(alumnos),
            "alumnos": alumnos
        }

    if dominio == "usuarios" and operacion == "profesores_por_carrera":
        nombre_carrera = entidades.get("carrera")

        if not nombre_carrera:
            return respuesta_aclaracion(
                "Indica el nombre de la carrera para consultar sus profesores."
            )

        profesores = profesores_por_carrera(nombre_carrera)

        if not profesores:
            return respuesta_sin_resultados(
                f"No encontré profesores asignados a la carrera {nombre_carrera}."
            )

        return {
            "tipo_reporte": "profesores_por_carrera",
            "carrera_buscada": nombre_carrera,
            "total": len(profesores),
            "profesores": profesores
        }

    if dominio == "usuarios" and operacion == "cantidad_profesores":
        return {
            "tipo_reporte": "cantidad_profesores",
            "resultado": cantidad_profesores_general()
        }

    if dominio == "usuarios" and operacion == "cantidad_alumnos":
        return {
            "tipo_reporte": "cantidad_alumnos",
            "resultado": cantidad_alumnos_general()
        }

    # =========================
    # FINANCIERO
    # =========================

    if dominio == "financiero" and operacion == "alumnos_con_deuda":
        alumnos = alumnos_con_deuda()

        if not alumnos:
            return {
                "tipo_reporte": "alumnos_con_deuda",
                "total": 0,
                "alumnos": [],
                "mensaje": "No encontré alumnos con deuda pendiente."
            }

        return {
            "tipo_reporte": "alumnos_con_deuda",
            "total": len(alumnos),
            "alumnos": alumnos
        }

    if dominio == "financiero" and operacion == "deuda_alumno":
        alumno_dni = entidades.get("alumno_dni")
        nombre_alumno = entidades.get("alumno")

        if alumno_dni:
            deuda = deuda_alumno_por_dni(alumno_dni)

            if not deuda:
                return respuesta_sin_resultados(
                    "No encontré deuda registrada para ese alumno."
                )

            return {
                "tipo_reporte": "deuda_alumno",
                "dni": alumno_dni,
                "deuda": deuda
            }

        if not nombre_alumno:
            return respuesta_aclaracion(
                "Indica el DNI o nombre del alumno para consultar su deuda."
            )

        alumnos = buscar_alumnos_financiero_por_nombre(nombre_alumno)

        alumno = resolver_unico(
            "alumno",
            alumnos,
            plan,
            f"Encontré varios alumnos parecidos a {nombre_alumno}. Elige uno."
        )

        if isinstance(alumno, dict) and alumno.get("requiere_seleccion"):
            return alumno

        if not alumno:
            return respuesta_sin_resultados(
                f"No encontré alumnos con el nombre {nombre_alumno} en registros financieros."
            )

        deuda = deuda_alumno_por_dni(alumno["dni"])

        if not deuda:
            return respuesta_sin_resultados(
                f"El alumno {alumno.get('alumno')} existe, pero no tiene deuda registrada."
            )

        return {
            "tipo_reporte": "deuda_alumno",
            "alumno": alumno,
            "deuda": deuda
        }

    if dominio == "financiero" and operacion == "pagos_alumno":
        alumno_dni = entidades.get("alumno_dni")
        nombre_alumno = entidades.get("alumno")

        if alumno_dni:
            pagos = pagos_alumno_por_dni(alumno_dni)

            if not pagos:
                return respuesta_sin_resultados(
                    "No encontré pagos registrados para ese alumno."
                )

            return {
                "tipo_reporte": "pagos_alumno",
                "dni": alumno_dni,
                "pagos": pagos
            }

        if not nombre_alumno:
            return respuesta_aclaracion(
                "Indica el DNI o nombre del alumno para consultar sus pagos."
            )

        alumnos = buscar_alumnos_financiero_por_nombre(nombre_alumno)

        alumno = resolver_unico(
            "alumno",
            alumnos,
            plan,
            f"Encontré varios alumnos parecidos a {nombre_alumno}. Elige uno."
        )

        if isinstance(alumno, dict) and alumno.get("requiere_seleccion"):
            return alumno

        if not alumno:
            return respuesta_sin_resultados(
                f"No encontré alumnos con el nombre {nombre_alumno} en registros financieros."
            )

        pagos = pagos_alumno_por_dni(alumno["dni"])

        if not pagos:
            return respuesta_sin_resultados(
                f"El alumno {alumno.get('alumno')} existe, pero no tiene pagos registrados."
            )

        return {
            "tipo_reporte": "pagos_alumno",
            "alumno": alumno,
            "pagos": pagos
        }

    if dominio == "financiero" and operacion == "deudas_por_carrera":
        nombre_carrera = entidades.get("carrera")

        if not nombre_carrera:
            return respuesta_aclaracion(
                "Indica la carrera para consultar las deudas."
            )

        deudas = deudas_por_carrera(nombre_carrera)

        if not deudas:
            return {
                "tipo_reporte": "deudas_por_carrera",
                "carrera_buscada": nombre_carrera,
                "total": 0,
                "deudas": [],
                "mensaje": f"No encontré deudas pendientes en la carrera {nombre_carrera}."
            }

        return {
            "tipo_reporte": "deudas_por_carrera",
            "carrera_buscada": nombre_carrera,
            "total": len(deudas),
            "deudas": deudas
        }

    if dominio == "financiero" and operacion == "deudas_por_modulo":
        modulo_id = entidades.get("modulo_id")
        nombre_modulo = entidades.get("modulo")

        if modulo_id:
            deudas = deudas_por_modulo_id(modulo_id)

            if not deudas:
                return {
                    "tipo_reporte": "deudas_por_modulo",
                    "total": 0,
                    "deudas": [],
                    "mensaje": "No encontré deudas pendientes en el módulo seleccionado."
                }

            return {
                "tipo_reporte": "deudas_por_modulo",
                "total": len(deudas),
                "deudas": deudas
            }

        if not nombre_modulo:
            return respuesta_aclaracion(
                "Indica el nombre del módulo para consultar sus deudas."
            )

        modulos = buscar_modulos_por_nombre(nombre_modulo)

        modulo = resolver_unico(
            "modulo",
            modulos,
            plan,
            f"Encontré varios módulos parecidos a {nombre_modulo}. Elige uno."
        )

        if isinstance(modulo, dict) and modulo.get("requiere_seleccion"):
            return modulo

        if not modulo:
            return respuesta_sin_resultados(
                f"No encontré módulos con el nombre {nombre_modulo}."
            )

        deudas = deudas_por_modulo_id(modulo["id"])

        if not deudas:
            return {
                "tipo_reporte": "deudas_por_modulo",
                "modulo": modulo,
                "total": 0,
                "deudas": [],
                "mensaje": f"El módulo {modulo.get('modulo')} existe, pero no tiene deudas pendientes."
            }

        return {
            "tipo_reporte": "deudas_por_modulo",
            "modulo": modulo,
            "total": len(deudas),
            "deudas": deudas
        }

    if dominio == "financiero" and operacion == "resumen_pagos":
        resumen = resumen_pagos_general()

        if not resumen:
            return respuesta_sin_resultados(
                "No encontré información financiera registrada."
            )

        return {
            "tipo_reporte": "resumen_pagos",
            "resultado": resumen
        }

    # =========================
    # SALONES
    # =========================

    if dominio == "salones" and operacion == "cantidad_alumnos":
        salon_id = entidades.get("salon_id")
        nombre_salon = entidades.get("salon")

        if salon_id:
            resultado = cantidad_alumnos_por_salon_id(salon_id)

            if not resultado:
                return respuesta_sin_resultados(
                    "No encontré información del salón seleccionado."
                )

            return {
                "tipo_reporte": "cantidad_alumnos_salon",
                "resultado": resultado
            }

        if not nombre_salon:
            return respuesta_aclaracion(
                "Indica el nombre del salón para consultar la cantidad de alumnos."
            )

        salones = buscar_salones_por_nombre(nombre_salon)

        salon = resolver_unico(
            "salon",
            salones,
            plan,
            f"Encontré varios salones parecidos a {nombre_salon}. Elige uno."
        )

        if isinstance(salon, dict) and salon.get("requiere_seleccion"):
            return salon

        if not salon:
            return respuesta_sin_resultados(
                f"No encontré salones con el nombre {nombre_salon}."
            )

        return {
            "tipo_reporte": "cantidad_alumnos_salon",
            "salon": salon,
            "resultado": cantidad_alumnos_por_salon_id(salon["id"])
        }

    if dominio == "salones" and operacion == "profesores_salon":
        salon_id = entidades.get("salon_id")
        nombre_salon = entidades.get("salon")

        if salon_id:
            profesores = profesores_por_salon_id(salon_id)

            if not profesores:
                return respuesta_sin_resultados(
                    "No encontré profesores asignados al salón seleccionado."
                )

            return {
                "tipo_reporte": "profesores_salon",
                "profesores": profesores
            }

        if not nombre_salon:
            return respuesta_aclaracion(
                "Indica el nombre del salón para consultar sus profesores."
            )

        salones = buscar_salones_por_nombre(nombre_salon)

        salon = resolver_unico(
            "salon",
            salones,
            plan,
            f"Encontré varios salones parecidos a {nombre_salon}. Elige uno."
        )

        if isinstance(salon, dict) and salon.get("requiere_seleccion"):
            return salon

        if not salon:
            return respuesta_sin_resultados(
                f"No encontré salones con el nombre {nombre_salon}."
            )

        profesores = profesores_por_salon_id(salon["id"])

        if not profesores:
            return respuesta_sin_resultados(
                f"El salón {salon.get('salon')} existe, pero no tiene profesores asignados."
            )

        return {
            "tipo_reporte": "profesores_salon",
            "salon": salon,
            "profesores": profesores
        }

    if dominio == "salones" and operacion in ["detalle_salon", "modulos_salon"]:
        salon_id = entidades.get("salon_id")
        nombre_salon = entidades.get("salon")

        if salon_id:
            resumen = resumen_plantilla_estudio_por_salon_id(salon_id)

            if not resumen:
                return respuesta_sin_resultados(
                    "No encontré información del salón o plantilla seleccionada."
                )

            return {
                "tipo_reporte": "detalle_plantilla_estudio",
                "resumen": resumen,
                "modulos": modulos_por_salon_id(salon_id),
                "detalle": detalle_plantilla_estudio_por_salon_id(salon_id)
            }

        if not nombre_salon:
            return respuesta_aclaracion(
                "Indica el nombre del salón o plantilla de estudio para consultar sus módulos y alumnos."
            )

        salones = buscar_salones_por_nombre(nombre_salon)

        salon = resolver_unico(
            "salon",
            salones,
            plan,
            f"Encontré varios salones o plantillas parecidas a {nombre_salon}. Elige una."
        )

        if isinstance(salon, dict) and salon.get("requiere_seleccion"):
            return salon

        if not salon:
            return respuesta_sin_resultados(
                f"No encontré salones o plantillas de estudio con el nombre {nombre_salon}."
            )

        salon_id = salon["id"]

        return {
            "tipo_reporte": "detalle_plantilla_estudio",
            "salon": salon,
            "resumen": resumen_plantilla_estudio_por_salon_id(salon_id),
            "modulos": modulos_por_salon_id(salon_id),
            "detalle": detalle_plantilla_estudio_por_salon_id(salon_id)
        }

    # =========================
    # ACADÉMICO
    # =========================

    if dominio == "academico" and operacion == "alumnos_modulo":
        modulo_id = entidades.get("modulo_id")
        nombre_modulo = entidades.get("modulo")

        if modulo_id:
            alumnos = alumnos_por_modulo_id(modulo_id)

            if not alumnos:
                return respuesta_sin_resultados(
                    "No encontré alumnos matriculados en el módulo seleccionado."
                )

            return {
                "tipo_reporte": "alumnos_modulo",
                "alumnos": alumnos
            }

        if not nombre_modulo:
            return respuesta_aclaracion(
                "Indica el nombre del módulo para consultar sus alumnos."
            )

        modulos = buscar_modulos_por_nombre(nombre_modulo)

        modulo = resolver_unico(
            "modulo",
            modulos,
            plan,
            f"Encontré varios módulos parecidos a {nombre_modulo}. Elige uno."
        )

        if isinstance(modulo, dict) and modulo.get("requiere_seleccion"):
            return modulo

        if not modulo:
            return respuesta_sin_resultados(
                f"No encontré módulos con el nombre {nombre_modulo}."
            )

        return {
            "tipo_reporte": "alumnos_modulo",
            "modulo": modulo,
            "alumnos": alumnos_por_modulo_id(modulo["id"])
        }

    if dominio == "academico" and operacion in ["aprobados_reprobados", "rendimiento_profesor"]:
        profesor_dni = entidades.get("profesor_dni")
        modulo_id = entidades.get("modulo_id")

        nombre_profesor = entidades.get("profesor")
        nombre_modulo = entidades.get("modulo")

        if profesor_dni:
            resultado = aprobados_reprobados_por_profesor_dni(profesor_dni)

            if not resultado:
                return respuesta_sin_resultados(
                    "No encontré notas registradas para el profesor seleccionado."
                )

            return {
                "tipo_reporte": "aprobados_reprobados_profesor",
                "resultado": resultado,
                "criterio": "Aprobado desde 13."
            }

        if modulo_id:
            resultado = aprobados_reprobados_por_modulo_id(modulo_id)

            if not resultado:
                return respuesta_sin_resultados(
                    "No encontré notas registradas para el módulo seleccionado."
                )

            return {
                "tipo_reporte": "aprobados_reprobados_modulo",
                "resultado": resultado,
                "criterio": "Aprobado desde 13."
            }

        if nombre_profesor:
            profesores = buscar_profesores_por_nombre(nombre_profesor)

            profesor = resolver_unico(
                "profesor",
                profesores,
                plan,
                f"Encontré varios profesores parecidos a {nombre_profesor}. Elige uno."
            )

            if isinstance(profesor, dict) and profesor.get("requiere_seleccion"):
                return profesor

            if not profesor:
                return respuesta_sin_resultados(
                    f"No encontré profesores con el nombre {nombre_profesor}."
                )

            resultado = aprobados_reprobados_por_profesor_dni(profesor["dni"])

            if not resultado:
                return respuesta_sin_resultados(
                    f"El profesor {profesor.get('name')} existe, pero no tiene notas registradas para analizar aprobados y reprobados."
                )

            return {
                "tipo_reporte": "aprobados_reprobados_profesor",
                "profesor": profesor,
                "resultado": resultado,
                "criterio": "Aprobado desde 13."
            }

        if nombre_modulo:
            modulos = buscar_modulos_por_nombre(nombre_modulo)

            modulo = resolver_unico(
                "modulo",
                modulos,
                plan,
                f"Encontré varios módulos parecidos a {nombre_modulo}. Elige uno."
            )

            if isinstance(modulo, dict) and modulo.get("requiere_seleccion"):
                return modulo

            if not modulo:
                return respuesta_sin_resultados(
                    f"No encontré módulos con el nombre {nombre_modulo}."
                )

            resultado = aprobados_reprobados_por_modulo_id(modulo["id"])

            if not resultado:
                return respuesta_sin_resultados(
                    f"El módulo {modulo.get('modulo')} existe, pero no tiene notas registradas para analizar aprobados y reprobados."
                )

            return {
                "tipo_reporte": "aprobados_reprobados_modulo",
                "modulo": modulo,
                "resultado": resultado,
                "criterio": "Aprobado desde 13."
            }

        return respuesta_aclaracion(
            "Indica el profesor o el módulo para analizar aprobados y reprobados."
        )

    return {
        "usar_flujo_anterior": True
    }