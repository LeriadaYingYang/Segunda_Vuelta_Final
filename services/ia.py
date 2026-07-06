import os
from dotenv import load_dotenv
from google import genai

from prompts import PROMPT_SISTEMA
from contexto_sistema import CONTEXTO_IISEM
from services.memoria.memoria_chat import (
    guardar_mensaje,
    guardar_ultimo_usuario,
    guardar_contexto,
    obtener_sesion,
    obtener_opciones,
    limpiar_opciones,
    guardar_opciones,
    guardar_consulta_pendiente,
    obtener_consulta_pendiente,
    limpiar_consulta_pendiente,
    guardar_plan_analitico,
)
from services.interprete.interprete_ia import interpretar_pregunta
from services.motor.motor_consultas import ejecutar_accion_interpretada
from services.consultas.consultas_director import buscar_director_por_id
from services.analitico.planificador import crear_plan_analitico
from services.analitico.ejecutor import ejecutar_plan_analitico
from services.auditoria.auditoria_chat import guardar_auditoria_chat

load_dotenv()

cliente = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

MODELOS = [
    "models/gemini-3.5-flash",
    "models/gemini-3.1-flash-lite",
    "models/gemini-2.5-flash",
    "models/gemini-2.5-flash-lite",
    "models/gemini-2.0-flash",
    "models/gemini-2.0-flash-lite"
]


def limpiar_respuesta(texto):
    if not texto:
        return "No se recibió respuesta del asistente."

    for simbolo in ["**", "*", "#", "`", "```"]:
        texto = texto.replace(simbolo, "")

    return texto.strip()


def generar_respuesta(modelo, contenido):
    respuesta = cliente.models.generate_content(
        model=modelo,
        contents=contenido
    )

    return limpiar_respuesta(respuesta.text)


def generar_con_modelos(contenido):
    for modelo in MODELOS:
        try:
            return generar_respuesta(modelo, contenido)

        except Exception as e:
            error = str(e)

            if "503" in error or "UNAVAILABLE" in error:
                continue

            if "429" in error or "RESOURCE_EXHAUSTED" in error:
                continue

            if "404" in error or "400" in error:
                continue

            raise

    return "Los modelos de IA están ocupados temporalmente. Intente nuevamente en unos minutos."


def actualizar_memoria(session_id, intent, datos):
    guardar_contexto(session_id, intent)

    if not datos:
        return

    if isinstance(datos, list):
        guardar_ultimo_usuario(session_id, datos)
        return

    if isinstance(datos, dict):
        if datos.get("alumno"):
            guardar_ultimo_usuario(session_id, datos["alumno"])
            return

        if datos.get("profesor"):
            guardar_ultimo_usuario(session_id, datos["profesor"])
            return

        if datos.get("dni"):
            guardar_ultimo_usuario(session_id, datos)
            return


def construir_prompt_respuesta(pregunta, sesion, intent, datos_consultados, director_actual=None):
    return f"""
{PROMPT_SISTEMA}

Contexto del sistema IISEM:
{CONTEXTO_IISEM}

Historial reciente:
{sesion["mensajes"]}

Contexto del director logueado:
{director_actual}

Contexto conversacional:
Persona consultada recientemente: {sesion.get("ultimo_usuario")}
Alumno consultado recientemente: {sesion.get("ultimo_alumno")}
Profesor consultado recientemente: {sesion.get("ultimo_profesor")}
DNI consultado recientemente: {sesion.get("ultimo_dni")}
Última acción consultada: {sesion.get("ultima_accion")}
Último contexto consultado: {sesion.get("ultimo_contexto")}

Intención interpretada:
{intent}

Datos reales desde MySQL:
{datos_consultados}

Pregunta:
{pregunta}

Reglas:
Usa primero los datos reales.
Si la consulta está vacía, indica que no se encontraron registros reales.
Si Datos reales desde MySQL contiene información útil, nunca digas que no tienes acceso a esos datos.
Si tipo_reporte, alumno, pagos, notas, asistencia o resultado contienen registros, redacta la respuesta usando esos datos.
No respondas con orientación del módulo cuando ya hay datos reales consultados.
No digas que no tienes acceso si hubo una consulta a MySQL.
La memoria solo sirve para recordar alumno, profesor, DNI o contexto.
No uses respuestas anteriores como datos actuales.
Para notas, pagos y asistencia usa únicamente los datos reales consultados desde MySQL en esta pregunta.
Si hay varios registros, no adivines. Indica que el usuario debe elegir una opción.
No inventes datos.
No uses Markdown.
No uses asteriscos.
No uses negritas.
Responde breve y claro.
Cuando respondas datos académicos, no muestres nombres técnicos de columnas como academic_status, financial_status, study_module_id, user_status o access_status. Traduce esos campos a lenguaje natural.
Para pagos:
Resume monto total, monto pagado, deuda pendiente y estado financiero.
Si hay cronograma, menciona cuotas pagadas y pendientes de forma clara.
No muestres cálculos internos si no son necesarios.
Para notas:
Indica módulo, promedio, notas registradas y si faltan notas por completar.
Si hay muchas notas, resume por módulo y ofrece ver el detalle.
Para asistencia de alumnos:
Resume presentes, tardanzas, faltas, justificaciones y sesiones sin registro.
Para asistencia de profesores:
Usa el campo teaching_hours o total_horas enviado desde MySQL.
No recalcules las horas usando check_in_time y check_out_time porque puede variar por segundos.
Resume presentes, tardanzas, faltas, justificaciones, sesiones sin registro y horas dictadas.
Si los datos reales están vacíos:
Responde que no se encontraron registros reales para esa consulta.
Pide un dato más específico como DNI, nombre completo, salón o módulo.
No muestres listas demasiado largas.
Resume primero y ofrece ver detalle si el usuario lo solicita.
El director logueado es la persona que está escribiendo en el chat.
Si el usuario pregunta "cómo me llamo", "quién soy", "cuál es mi nombre" o algo similar, responde usando únicamente el Contexto del director logueado.
No uses la persona consultada recientemente para responder preguntas sobre "yo", "me" o "mi nombre".
La persona consultada recientemente solo sirve para consultas como "sus pagos", "sus notas", "su asistencia" o "su horario".
Para reportes de profesores:
Si recibes tipo_reporte detalle_profesores, indica primero cuántos profesores se encontraron.
Luego muestra nombre, DNI, código, correo, estado y módulos asignados.
No digas que falta un profesor seleccionado cuando la consulta sea sobre todos los profesores.
Para profesores por carrera:
Si recibes tipo_reporte profesores_por_carrera, indica primero la carrera buscada y cuántos profesores se encontraron.
Luego muestra nombre, DNI, código, correo, especialidad, estado, módulos asignados y salones asignados.
No digas que no existe segmentación por carrera si los datos reales ya vienen filtrados por carrera.
No mezcles profesores de otras carreras.
Para reportes de alumnos:
Si recibes tipo_reporte detalle_alumnos, indica primero cuántos alumnos se encontraron.
Luego muestra nombre, DNI, código, correo, estado, módulos matriculados y salones asociados.
No digas que falta un alumno seleccionado cuando la consulta sea sobre todos los alumnos.
Para reportes generales:
Si los datos reales contienen una lista, resume la lista de forma ordenada.
No respondas como si faltara un nombre específico cuando la pregunta pide todos los registros.
Para alumnos por carrera:
Si recibes tipo_reporte alumnos_por_carrera, indica primero la carrera buscada y cuántos alumnos se encontraron.
Luego muestra nombre, DNI, código, correo, estado, módulos matriculados y salones asociados.
No mezcles alumnos de otras carreras.
No digas que son todos los alumnos del sistema si la consulta fue por carrera.
Para guías operativas:
Si recibes tipo_reporte guia_operativa, responde como guía del sistema IISEM.
Indica el módulo, la ruta visual, una explicación breve y los pasos ordenados.
Incluye advertencias importantes si existen.
No inventes botones que no aparezcan en la guía.
No digas que consultaste MySQL, porque esta es una orientación de uso del sistema.
"""


def formatear_opciones(datos_consultados):
    tipo = datos_consultados.get("tipo", "registro")
    opciones_lista = datos_consultados.get("opciones", [])

    opciones_texto = ""

    for i, opcion in enumerate(opciones_lista, start=1):
        nombre = opcion.get("name") or opcion.get("alumno") or opcion.get("profesor") or ""
        dni = opcion.get("dni") or ""
        codigo = opcion.get("codigo_usuario") or ""
        carrera = opcion.get("carrera") or ""
        salon = opcion.get("salon") or ""
        modulo = opcion.get("modulo") or ""

        estado = (
            opcion.get("user_status")
            or opcion.get("academic_status")
            or opcion.get("financial_status")
            or opcion.get("estado_modulo")
            or ""
        )

        partes = [
            nombre,
            f"DNI: {dni}" if dni else "",
            codigo,
            carrera,
            salon,
            modulo,
            estado
        ]

        linea = " - ".join([p for p in partes if p])
        opciones_texto += f"{i}. {linea}\n"

    mensaje = datos_consultados.get("mensaje") or f"Encontré varios resultados de tipo {tipo}."

    return (
        f"{mensaje}\n"
        f"Elige una opción escribiendo solo el número:\n\n"
        f"{opciones_texto}"
    )


def manejar_seleccion_pendiente(pregunta, session_id, opciones, director_actual=None):
    if not pregunta.strip().isdigit():
        return None

    indice = int(pregunta.strip()) - 1

    if indice < 0 or indice >= len(opciones["opciones"]):
        return (
            "La opción seleccionada no existe.\n"
            "Escribe solo el número de una de las opciones mostradas."
        )

    seleccion = opciones["opciones"][indice]
    intent_original = opciones.get("intent_original")

    limpiar_opciones(session_id)
    limpiar_consulta_pendiente(session_id)
    guardar_ultimo_usuario(session_id, seleccion)

    nombre = seleccion.get("name") or seleccion.get("alumno") or seleccion.get("profesor") or "usuario seleccionado"
    dni = seleccion.get("dni")

    if intent_original and intent_original.get("accion") == "plan_analitico":
        plan = intent_original.get("plan") or {}
        tipo = opciones.get("tipo")

        if tipo == "salon":
            plan.setdefault("entidades", {})
            plan["entidades"]["salon_id"] = seleccion.get("id")
            plan["entidades"]["salon"] = seleccion.get("salon") or seleccion.get("name")

        if tipo == "profesor":
            plan.setdefault("entidades", {})
            plan["entidades"]["profesor_dni"] = seleccion.get("dni")
            plan["entidades"]["profesor"] = seleccion.get("name") or seleccion.get("profesor")

        if tipo == "modulo":
            plan.setdefault("entidades", {})
            plan["entidades"]["modulo_id"] = seleccion.get("id")
            plan["entidades"]["modulo"] = seleccion.get("modulo") or seleccion.get("name")

        sesion_actualizada = obtener_sesion(session_id)
        datos_consultados = ejecutar_plan_analitico(plan, sesion_actualizada)

        contenido = construir_prompt_respuesta(
            pregunta,
            sesion_actualizada,
            {
                "accion": "plan_analitico",
                "plan": plan
            },
            datos_consultados,
            director_actual
        )

        respuesta = generar_con_modelos(contenido)
        guardar_mensaje(session_id, "asistente", respuesta)
        return respuesta

    if intent_original and dni:
        intent_original["dni"] = dni
        intent_original["nombre"] = None
        intent_original["referencia"] = None

        sesion_actualizada = obtener_sesion(session_id)
        datos_consultados = ejecutar_accion_interpretada(intent_original, sesion_actualizada)

        actualizar_memoria(session_id, intent_original, datos_consultados)

        sesion_actualizada = obtener_sesion(session_id)

        pregunta_contextual = (
            f"El usuario seleccionó la opción {indice + 1}: {nombre}. "
            f"Continúa respondiendo la consulta original usando esta selección."
        )

        contenido = construir_prompt_respuesta(
            pregunta_contextual,
            sesion_actualizada,
            intent_original,
            datos_consultados,
            director_actual
        )

        respuesta = generar_con_modelos(contenido)
        guardar_mensaje(session_id, "asistente", respuesta)
        return respuesta

    return (
        f"Seleccionaste la opción {indice + 1}: {nombre}, DNI {dni or 'sin DNI'}.\n"
        f"Ahora puedes consultarme sobre sus pagos, notas, asistencia, horarios o estado general."
    )


def responder_con_gemini(pregunta, session_id="director", director_id=None):
    try:
        guardar_mensaje(session_id, "usuario", pregunta)
        director_actual = None

        if director_id:
            director_actual = buscar_director_por_id(director_id)
        opciones = obtener_opciones(session_id)

        if opciones:
            respuesta_seleccion = manejar_seleccion_pendiente(
            pregunta,
            session_id,
            opciones,
            director_actual
        )

            if respuesta_seleccion:
                return respuesta_seleccion

        sesion = obtener_sesion(session_id)

        consulta_pendiente = obtener_consulta_pendiente(session_id)

        if consulta_pendiente:
            intent_pendiente = consulta_pendiente.get("intent")

            if intent_pendiente:
                pregunta_limpia = pregunta.strip()

                if pregunta_limpia and not pregunta_limpia.isdigit():
                    intent_pendiente["nombre"] = pregunta_limpia
                    intent_pendiente["dni"] = None
                    intent_pendiente["referencia"] = None

                    limpiar_consulta_pendiente(session_id)

                    datos_consultados = ejecutar_accion_interpretada(intent_pendiente, sesion)

                    if isinstance(datos_consultados, dict) and datos_consultados.get("sin_resultados"):
                        mensaje = datos_consultados.get("mensaje") or "No se encontraron registros reales para esa búsqueda."
                        guardar_mensaje(session_id, "asistente", mensaje)
                        return mensaje

                    if isinstance(datos_consultados, dict) and datos_consultados.get("requiere_seleccion"):
                        guardar_opciones(
                            session_id,
                            datos_consultados.get("tipo"),
                            datos_consultados.get("opciones", []),
                            datos_consultados.get("intent_original") or intent_pendiente
                        )

                        return formatear_opciones(datos_consultados)

                    actualizar_memoria(session_id, intent_pendiente, datos_consultados)

                    sesion = obtener_sesion(session_id)

                    contenido = construir_prompt_respuesta(
                        pregunta,
                        sesion,
                        intent_pendiente,
                        datos_consultados,
                        director_actual
                    )

                    respuesta = generar_con_modelos(contenido)
                    guardar_mensaje(session_id, "asistente", respuesta)
                    return respuesta

        plan = crear_plan_analitico(pregunta, sesion, director_actual)
        guardar_plan_analitico(session_id, plan)
        if plan.get("dominio") == "usuarios" and plan.get("operacion") in [
            "detalle_profesores",
            "detalle_alumnos",
            "cantidad_profesores",
            "cantidad_alumnos"
        ]:
            plan["usar_modo_analitico"] = True
            plan["requiere_aclaracion"] = False
            plan["pregunta_aclaracion"] = None

            if plan.get("operacion") == "detalle_profesores":
                plan.setdefault("entidades", {})
                plan["entidades"]["profesor"] = None

            if plan.get("operacion") == "detalle_alumnos":
                plan.setdefault("entidades", {})
                plan["entidades"]["alumno"] = None
        

        if plan.get("usar_modo_analitico"):
            datos_analiticos = ejecutar_plan_analitico(plan, sesion)

            if isinstance(datos_analiticos, dict) and datos_analiticos.get("usar_flujo_anterior"):
                pass
            else:
                if isinstance(datos_analiticos, dict) and datos_analiticos.get("requiere_aclaracion"):
                    mensaje = datos_analiticos.get("mensaje")
                    guardar_mensaje(session_id, "asistente", mensaje)
                    return mensaje

                if isinstance(datos_analiticos, dict) and datos_analiticos.get("sin_resultados"):
                    mensaje = datos_analiticos.get("mensaje")
                    guardar_mensaje(session_id, "asistente", mensaje)
                    return mensaje

                if isinstance(datos_analiticos, dict) and datos_analiticos.get("requiere_seleccion"):
                    guardar_opciones(
                        session_id,
                        datos_analiticos.get("tipo"),
                        datos_analiticos.get("opciones", []),
                        datos_analiticos.get("intent_original")
                    )
                    return formatear_opciones(datos_analiticos)

                contenido = construir_prompt_respuesta(
                    pregunta,
                    sesion,
                    {
                        "accion": "plan_analitico",
                        "plan": plan
                    },
                    datos_analiticos,
                    director_actual
                )

                respuesta = generar_con_modelos(contenido)

                guardar_auditoria_chat(
                    session_id=session_id,
                    director_id=director_id,
                    pregunta=pregunta,
                    director_actual=director_actual,
                    sesion=sesion,
                    plan_analitico=plan,
                    datos_consultados=datos_analiticos,
                    respuesta=respuesta,
                    origen="modo_analitico"
)

                guardar_mensaje(session_id, "asistente", respuesta)
                return respuesta

        intent = interpretar_pregunta(pregunta, sesion)

        mensaje_validacion = validar_intent_antes_de_consultar(intent, sesion, pregunta)

        if mensaje_validacion:
            if isinstance(mensaje_validacion, dict):
                mensaje = mensaje_validacion.get("mensaje")

                if mensaje_validacion.get("guardar_pendiente"):
                    guardar_consulta_pendiente(
                        session_id,
                        mensaje_validacion.get("intent"),
                        mensaje
                    )

                guardar_mensaje(session_id, "asistente", mensaje)
                return mensaje

            guardar_mensaje(session_id, "asistente", mensaje_validacion)
            return mensaje_validacion

        datos_consultados = ejecutar_accion_interpretada(intent, sesion)
        
        if isinstance(datos_consultados, dict) and datos_consultados.get("sin_resultados"):
            mensaje = datos_consultados.get("mensaje") or "No se encontraron registros reales para esa búsqueda."
            guardar_mensaje(session_id, "asistente", mensaje)
            return mensaje
        
        if isinstance(datos_consultados, dict) and datos_consultados.get("requiere_seleccion"):
            guardar_opciones(
                session_id,
                datos_consultados.get("tipo"),
                datos_consultados.get("opciones", []),
                datos_consultados.get("intent_original") or intent
            )

            return formatear_opciones(datos_consultados)

        actualizar_memoria(session_id, intent, datos_consultados)

        sesion = obtener_sesion(session_id)

        contenido = construir_prompt_respuesta(
            pregunta,
            sesion,
            intent,
            datos_consultados,
            director_actual
        )

        respuesta = generar_con_modelos(contenido)

        guardar_auditoria_chat(
            session_id=session_id,
            director_id=director_id,
            pregunta=pregunta,
            director_actual=director_actual,
            sesion=sesion,
            plan_analitico=None,
            datos_consultados=datos_consultados,
            respuesta=respuesta,
            origen="flujo_anterior"
        )

        guardar_mensaje(session_id, "asistente", respuesta)

        return respuesta

    except Exception as e:
        print("ERROR EN responder_con_gemini:", str(e))

        guardar_auditoria_chat(
            session_id=session_id,
            director_id=director_id,
            pregunta=pregunta,
            director_actual=None,
            sesion=None,
            plan_analitico=None,
            datos_consultados=None,
            respuesta=None,
            origen="error",
            error=e
        )

        return (
            "No pude completar esa consulta en este momento. "
            "Es posible que esa sección todavía no esté habilitada para el asistente "
            "o que falte ajustar la consulta con la estructura real de la base de datos. "
            "Intenta con una consulta más específica, por ejemplo: alumnos de una carrera, "
            "profesores por carrera, deudas o resumen de pagos."
        )

def validar_intent_antes_de_consultar(intent, sesion, pregunta):
    accion = intent.get("accion")
    entidad = intent.get("entidad")
    dni = intent.get("dni")
    nombre = intent.get("nombre")
    referencia = intent.get("referencia")

    ultimo_alumno = sesion.get("ultimo_alumno")
    ultimo_profesor = sesion.get("ultimo_profesor")
    ultimo_usuario = sesion.get("ultimo_usuario")

    acciones_alumno = [
        "alumno_estado_general",
        "alumno_notas",
        "alumno_pagos",
        "alumno_horarios"
    ]

    acciones_profesor = [
        "profesor_modulos",
        "profesor_horarios"
    ]

    acciones_asistencia = [
        "alumno_asistencia",
        "profesor_asistencia"
    ]

    if accion in acciones_alumno:
        if entidad and entidad != "alumno":
            return (
                "Esa consulta corresponde a un alumno.\n"
                "Indica el DNI o nombre del alumno para poder buscar sus datos."
            )

        if referencia == "ultimo":
            if ultimo_alumno:
                return None

            if ultimo_usuario and ultimo_usuario.get("role") == "alumno":
                return None

            return (
                "No tengo un alumno seleccionado en la conversación.\n"
                "Indica el DNI o nombre del alumno."
            )

        if not dni and not nombre:
            return {
                "mensaje": (
                    "Para consultar esa información necesito identificar al alumno.\n"
                    "Indica su DNI o nombre completo."
                ),
                "guardar_pendiente": True,
                "intent": intent
            }

    if accion in acciones_profesor:
        if entidad and entidad != "profesor":
            return (
                "Esa consulta corresponde a un profesor.\n"
                "Indica el DNI o nombre del profesor."
            )

        if referencia == "ultimo":
            if ultimo_profesor:
                return None

            if ultimo_usuario and ultimo_usuario.get("role") == "profesor":
                return None

            return (
                "No tengo un profesor seleccionado en la conversación.\n"
                "Indica el DNI o nombre del profesor."
            )

        if not dni and not nombre:
            return {
                "mensaje": (
                    "Para consultar esa información necesito identificar al profesor.\n"
                    "Indica su DNI o nombre completo."
                ),
                "guardar_pendiente": True,
                "intent": intent
            }

    if accion in acciones_asistencia:
        if referencia == "ultimo":
            if ultimo_alumno or ultimo_profesor:
                return None

            if ultimo_usuario:
                return None

            return (
                "No tengo un alumno o profesor seleccionado en la conversación.\n"
                "Indica si deseas consultar asistencia de alumno o profesor, junto con su DNI o nombre."
            )

        if not dni and not nombre:
            return {
                "mensaje": (
                    "Para consultar asistencia necesito identificar a la persona.\n"
                    "Indica si es alumno o profesor y coloca su DNI o nombre."
                ),
                "guardar_pendiente": True,
                "intent": intent
            }

        if not entidad:
            return (
                "La asistencia puede ser de alumno o profesor.\n"
                "Indica a cuál te refieres para consultar correctamente."
            )

    if accion == "orientacion_general":
        if accion == "profesor_asistencia" and pregunta_pide_horas_profesor(pregunta):
            if not intent.get("mes"):
                return (
                    "Para calcular las horas trabajadas del profesor necesito que indiques el mes.\n"
                    "Por ejemplo: horas trabajadas del profesor Carlos en julio."
                )
        return None

    return None

def pregunta_pide_horas_profesor(pregunta):
    texto = pregunta.lower()

    palabras = [
        "horas trabajadas",
        "horas dictadas",
        "horas asistidas",
        "cuantas horas",
        "cuántas horas",
        "hora trabajada",
        "hora dictada"
    ]

    return any(palabra in texto for palabra in palabras)