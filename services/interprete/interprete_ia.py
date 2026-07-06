import json
import os
from dotenv import load_dotenv
from google import genai

from services.interprete.intenciones import detectar_intencion_basica
from services.interprete.catalogo_acciones import accion_permitida

load_dotenv()

cliente = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
MODELO_INTERPRETE = "models/gemini-3.1-flash-lite"


def crear_intencion_segura():
    return {
        "accion": "orientacion_general",
        "entidad": None,
        "nombre": None,
        "dni": None,
        "referencia": None,
        "mes": None,
        "bloqueado": False,
        "motivo": None
    }


def limpiar_json_respuesta(texto):
    if not texto:
        return ""

    texto = texto.strip()
    texto = texto.replace("```json", "")
    texto = texto.replace("```", "")
    return texto.strip()


def completar_entidad_por_accion(intent):
    accion = intent.get("accion")

    if not intent.get("entidad"):
        if accion and accion.startswith("alumno_"):
            intent["entidad"] = "alumno"

        elif accion and accion.startswith("profesor_"):
            intent["entidad"] = "profesor"

        elif accion and accion.startswith("carrera_"):
            intent["entidad"] = "carrera"

        elif accion and accion.startswith("plantilla_"):
            intent["entidad"] = "plantilla"

        elif accion and accion.startswith("salon_"):
            intent["entidad"] = "salon"

        elif accion in ["resumen_director", "resumen_pagos", "resumen_notas"]:
            intent["entidad"] = "estadistica"

    return intent


def validar_intencion(intent):
    if not isinstance(intent, dict):
        return crear_intencion_segura()

    base = crear_intencion_segura()
    base.update(intent)

    if not accion_permitida(base.get("accion")):
        base["accion"] = "orientacion_general"
        base["entidad"] = None

    return completar_entidad_por_accion(base)


def interpretar_pregunta(pregunta, sesion):
    intencion_basica = detectar_intencion_basica(pregunta)

    if intencion_basica.get("bloqueado"):
        return intencion_basica

    prompt = f"""
Eres el intérprete del asistente IISEM.
Tu única tarea es convertir la pregunta del usuario en JSON puro.

No uses Markdown.
No expliques nada.
No inventes datos.
No generes SQL.
No respondas la pregunta.
Solo devuelve JSON válido.

Acciones permitidas:
- alumno_buscar
- alumno_estado_general
- alumno_notas
- alumno_pagos
- alumno_asistencia
- alumno_horarios
- profesor_buscar
- profesor_modulos
- profesor_asistencia
- carrera_listar
- carrera_detalle
- plantilla_listar
- plantilla_detalle
- salon_listar
- salon_detalle
- resumen_director
- resumen_pagos
- resumen_notas
- orientacion_general
- profesor_cantidad
- profesor_por_salon
- profesor_por_modulo

Entidades permitidas:
- alumno
- profesor
- carrera
- plantilla
- salon
- nota
- pago
- asistencia
- estadistica

Reglas:
1. Si pregunta por un alumno, usa entidad "alumno".
2. Si pregunta por un profesor, usa entidad "profesor".
3. Si menciona deuda, debe, pagos, cuotas, pendiente o pagó, usa accion "alumno_pagos".
4. Si menciona notas, promedio, cursos, módulos o rendimiento de un alumno, usa accion "alumno_notas".
5. Si menciona asistencia, faltas o tardanzas de un alumno, usa accion "alumno_asistencia".
6. Si menciona asistencia, horas trabajadas, ingreso, salida, faltas o tardanzas de un profesor, usa accion "profesor_asistencia".
7. Si pregunta algo general del alumno, usa accion "alumno_estado_general".
8. Si solo quiere buscar un alumno, usa accion "alumno_buscar".
9. Si solo quiere buscar un profesor, usa accion "profesor_buscar".
10. Si pide carreras, usa accion "carrera_listar".
11. Si pide plantillas, usa accion "plantilla_listar".
12. Si pide salones o aulas, usa accion "salon_listar".
13. Si pide resumen, dashboard o panel general, usa accion "resumen_director".
14. Si dice "sus", "su", "ese alumno", "ese profesor", "el anterior", usa referencia "ultimo".
15. Si no sabes qué acción usar, usa "orientacion_general".
16. Si pide eliminar, borrar, modificar base de datos, contraseñas, API key o .env, usa bloqueado true.
17. Si pregunta cuántos profesores hay, usa accion "profesor_cantidad".
18. Si pregunta qué profesor fue asignado a un salón, usa accion "profesor_por_salon" y coloca el nombre del salón en "nombre".
19. Si pregunta quién dicta o qué profesor tiene un módulo, usa accion "profesor_por_modulo" y coloca el módulo en "nombre".
20. Si el usuario menciona un mes como enero, febrero, marzo, abril, mayo, junio, julio, agosto, septiembre, setiembre, octubre, noviembre o diciembre, devuelve el número del mes en el campo "mes".

Intención básica detectada:
{intencion_basica}

Memoria:
{sesion}

Pregunta:
{pregunta}

Devuelve exactamente este formato:
{{
  "accion": "accion_permitida",
  "entidad": null,
  "nombre": null,
  "dni": null,
  "referencia": null,
  "mes": null,
  "bloqueado": false,
  "motivo": null
}}
"""

    try:
        respuesta = cliente.models.generate_content(
            model=MODELO_INTERPRETE,
            contents=prompt
        )

        texto = limpiar_json_respuesta(respuesta.text)
        intent = json.loads(texto)

        if not intent.get("dni"):
            intent["dni"] = intencion_basica.get("dni")

        if not intent.get("nombre"):
            intent["nombre"] = intencion_basica.get("nombre")

        if not intent.get("referencia"):
            intent["referencia"] = intencion_basica.get("referencia")

        if not intent.get("mes"):
            intent["mes"] = intencion_basica.get("mes")

        if not intent.get("entidad"):
            intent["entidad"] = intencion_basica.get("entidad")

        return validar_intencion(intent)

    except Exception:
        return validar_intencion(intencion_basica)