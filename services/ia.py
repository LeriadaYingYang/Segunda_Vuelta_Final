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
)
from services.interprete.interprete_ia import interpretar_pregunta
from services.motor.motor_consultas import ejecutar_accion_interpretada
from services.memoria.memoria_chat import obtener_opciones, limpiar_opciones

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

        if datos.get("dni"):
            guardar_ultimo_usuario(session_id, datos)
            return



def responder_con_gemini(pregunta, session_id="director"):
    try:
        guardar_mensaje(session_id, "usuario", pregunta)

        opciones = obtener_opciones(session_id)

        if opciones and pregunta.strip().isdigit():
            indice = int(pregunta.strip()) - 1

            if 0 <= indice < len(opciones["opciones"]):
                seleccion = opciones["opciones"][indice]
                limpiar_opciones(session_id)

                return f"Seleccionaste la opción {indice + 1}. Datos encontrados: {seleccion}"

        sesion = obtener_sesion(session_id)

        intent = interpretar_pregunta(pregunta, sesion)

        datos_consultados = ejecutar_accion_interpretada(intent, sesion)

        if isinstance(datos_consultados, dict) and datos_consultados.get("requiere_seleccion"):
            guardar_opciones(
                session_id,
                datos_consultados.get("tipo"),
                datos_consultados.get("opciones", [])
            )

            opciones_texto = ""

            for i, opcion in enumerate(datos_consultados.get("opciones", []), start=1):
                fecha = opcion.get("session_date") or opcion.get("payment_date") or ""
                modulo = opcion.get("modulo") or ""
                estado = opcion.get("asistencia") or opcion.get("financial_status") or ""

                opciones_texto += f"{i}. {fecha} - {modulo} - {estado}\n"

            return f"Encontré varios registros para {datos_consultados.get('alumno', {}).get('name', 'el alumno')}.\nElige una opción escribiendo el número:\n\n{opciones_texto}"

        actualizar_memoria(session_id, intent, datos_consultados)

        sesion = obtener_sesion(session_id)

        contenido = f"""
{PROMPT_SISTEMA}

Contexto del sistema IISEM:
{CONTEXTO_IISEM}

Historial reciente:
{sesion["mensajes"]}

Contexto conversacional:
Último usuario: {sesion.get("ultimo_usuario")}
Último alumno: {sesion.get("ultimo_alumno")}
Último profesor: {sesion.get("ultimo_profesor")}
Último DNI: {sesion.get("ultimo_dni")}
Última acción: {sesion.get("ultima_accion")}
Último contexto: {sesion.get("ultimo_contexto")}

Intención interpretada:
{intent}

Datos reales desde MySQL:
{datos_consultados}

Pregunta:
{pregunta}

Reglas:
Usa primero los datos reales.
Si la consulta está vacía, indica que no se encontraron registros reales.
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
Para asistencia de profesores, usa el campo teaching_hours o total_horas enviado desde MySQL. No recalcules las horas usando check_in_time y check_out_time porque puede variar por segundos.
"""

        for modelo in MODELOS:
            try:
                respuesta = generar_respuesta(modelo, contenido)
                guardar_mensaje(session_id, "asistente", respuesta)
                return respuesta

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

    except Exception:
        return "Ocurrió un problema al comunicarse con el asistente virtual."