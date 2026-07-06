import json
import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

cliente = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

MODELO_PLANIFICADOR = "models/gemini-3.1-flash-lite"


def limpiar_json(texto):
    if not texto:
        return "{}"

    texto = texto.strip()
    texto = texto.replace("```json", "")
    texto = texto.replace("```", "")
    return texto.strip()


def plan_base():
    return {
        "usar_modo_analitico": False,
        "dominio": "general",
        "operacion": "orientacion",
        "entidades": {
            "alumno": None,
            "alumno_dni": None,
            "profesor": None,
            "profesor_dni": None,
            "salon": None,
            "salon_id": None,
            "modulo": None,
            "modulo_id": None,
            "carrera": None
        },
        "filtros": {
            "mes": None,
            "fecha_inicio": None,
            "fecha_fin": None,
            "estado": None
        },
        "referencia": None,
        "requiere_busqueda": False,
        "requiere_aclaracion": False,
        "pregunta_aclaracion": None
    }


def normalizar_texto(valor):
    if valor is None:
        return None

    if not isinstance(valor, str):
        return valor

    valor = valor.strip()

    if valor == "":
        return None

    valores_vacios = [
        "todos",
        "todas",
        "todo",
        "toda",
        "general",
        "ninguno",
        "ninguna",
        "null",
        "none"
    ]

    if valor.lower() in valores_vacios:
        return None

    return valor


def normalizar_plan(plan):
    if not isinstance(plan, dict):
        return plan_base()

    base = plan_base()
    base.update(plan)

    entidades = base.get("entidades") or {}
    filtros = base.get("filtros") or {}

    entidades_completas = {
        "alumno": normalizar_texto(entidades.get("alumno")),
        "alumno_dni": entidades.get("alumno_dni"),
        "profesor": normalizar_texto(entidades.get("profesor")),
        "profesor_dni": entidades.get("profesor_dni"),
        "salon": normalizar_texto(entidades.get("salon")),
        "salon_id": entidades.get("salon_id"),
        "modulo": normalizar_texto(entidades.get("modulo")),
        "modulo_id": entidades.get("modulo_id"),
        "carrera": normalizar_texto(entidades.get("carrera"))
    }

    filtros_completos = {
        "mes": filtros.get("mes"),
        "fecha_inicio": filtros.get("fecha_inicio"),
        "fecha_fin": filtros.get("fecha_fin"),
        "estado": filtros.get("estado")
    }

    base["entidades"] = entidades_completas
    base["filtros"] = filtros_completos

    operaciones_analiticas = {
        "usuarios": [
        "buscar_alumno",
        "buscar_profesor",
        "detalle_alumnos",
        "detalle_profesores",
        "alumnos_por_carrera",
        "profesores_por_carrera",
        "cantidad_alumnos",
        "cantidad_profesores"
    ],
        "salones": [
            "cantidad_alumnos",
            "profesores_salon",
            "modulos_salon",
            "detalle_salon"
        ],
        "academico": [
            "notas_alumno",
            "aprobados_reprobados",
            "rendimiento_profesor",
            "avance_notas",
            "resumen_modulo",
            "alumnos_sin_notas",
            "alumnos_modulo"
        ],
        "asistencia": [
            "asistencia_alumno",
            "asistencia_profesor",
            "horas_profesor",
            "faltas_tardanzas"
        ],
        "financiero": [
            "pagos_alumno",
            "deuda_alumno",
            "alumnos_con_deuda",
            "deudas_por_carrera",
            "deudas_por_modulo",
            "resumen_pagos"
        ],
        "general": [
            "orientacion",
            "identidad_director",
            "resumen_director"
        ],
        "guia": [
            "registrar_usuario",
            "editar_usuario",
            "crear_plantilla_academica",
            "crear_plantilla_estudio",
            "asistencia_alumnos",
            "asistencia_profesores",
            "gestor_pagos",
            "gestor_notas",
            "solicitudes_admision",
            "diferencia_plantillas"
        ]
    }

    dominio = base.get("dominio")
    operacion = base.get("operacion")

    if dominio in operaciones_analiticas and operacion in operaciones_analiticas[dominio]:
        base["usar_modo_analitico"] = True

    if dominio == "usuarios" and operacion == "detalle_profesores":
        base["usar_modo_analitico"] = True
        base["requiere_busqueda"] = False
        base["requiere_aclaracion"] = False
        base["pregunta_aclaracion"] = None
        base["entidades"]["profesor"] = None

    if dominio == "usuarios" and operacion == "detalle_alumnos":
        base["usar_modo_analitico"] = True
        base["requiere_busqueda"] = False
        base["requiere_aclaracion"] = False
        base["pregunta_aclaracion"] = None
        base["entidades"]["alumno"] = None

    if dominio == "usuarios" and operacion == "alumnos_por_carrera":
        base["usar_modo_analitico"] = True
        base["requiere_busqueda"] = True

        if not base["entidades"].get("carrera"):
            base["requiere_aclaracion"] = True
            base["pregunta_aclaracion"] = "Indica el nombre de la carrera para consultar sus alumnos."
        else:
            base["requiere_aclaracion"] = False
            base["pregunta_aclaracion"] = None

    if dominio == "usuarios" and operacion == "profesores_por_carrera":
        base["usar_modo_analitico"] = True
        base["requiere_busqueda"] = True

        if not base["entidades"].get("carrera"):
            base["requiere_aclaracion"] = True
            base["pregunta_aclaracion"] = "Indica el nombre de la carrera para consultar sus profesores."
        else:
            base["requiere_aclaracion"] = False
            base["pregunta_aclaracion"] = None

    if dominio == "usuarios" and operacion in ["cantidad_profesores", "cantidad_alumnos"]:
        base["usar_modo_analitico"] = True
        base["requiere_busqueda"] = False
        base["requiere_aclaracion"] = False
        base["pregunta_aclaracion"] = None

    if dominio == "financiero" and operacion == "alumnos_con_deuda":
        base["usar_modo_analitico"] = True
        base["requiere_busqueda"] = True
        base["requiere_aclaracion"] = False
        base["pregunta_aclaracion"] = None
        base["entidades"]["alumno"] = None
        base["entidades"]["alumno_dni"] = None

    if dominio == "financiero" and operacion == "deudas_por_carrera":
        base["usar_modo_analitico"] = True
        base["requiere_busqueda"] = True

        if not base["entidades"].get("carrera"):
            base["requiere_aclaracion"] = True
            base["pregunta_aclaracion"] = "Indica la carrera para consultar las deudas."
        else:
            base["requiere_aclaracion"] = False
            base["pregunta_aclaracion"] = None

    if dominio == "financiero" and operacion == "deudas_por_modulo":
        base["usar_modo_analitico"] = True
        base["requiere_busqueda"] = True

        if not base["entidades"].get("modulo") and not base["entidades"].get("modulo_id"):
            base["requiere_aclaracion"] = True
            base["pregunta_aclaracion"] = "Indica el módulo para consultar las deudas."
        else:
            base["requiere_aclaracion"] = False
            base["pregunta_aclaracion"] = None

    if dominio == "financiero" and operacion in ["deuda_alumno", "pagos_alumno"]:
        base["usar_modo_analitico"] = True
        base["requiere_busqueda"] = True

        tiene_alumno = (
            base["entidades"].get("alumno")
            or base["entidades"].get("alumno_dni")
            or base.get("referencia") == "ultimo"
        )

        if not tiene_alumno:
            base["requiere_aclaracion"] = True
            base["pregunta_aclaracion"] = "Indica el DNI o nombre del alumno para consultar sus pagos o deuda."
        else:
            base["requiere_aclaracion"] = False
            base["pregunta_aclaracion"] = None

    if dominio == "financiero" and operacion == "resumen_pagos":
        base["usar_modo_analitico"] = True
        base["requiere_busqueda"] = True
        base["requiere_aclaracion"] = False
        base["pregunta_aclaracion"] = None

    if dominio == "guia":
        base["usar_modo_analitico"] = True
        base["requiere_busqueda"] = False
        base["requiere_aclaracion"] = False
        base["pregunta_aclaracion"] = None

    return base


def crear_plan_analitico(pregunta, sesion, director_actual=None):
    prompt = f"""
Eres el planificador inteligente de consultas del sistema IISEM.

Tu tarea es analizar la pregunta del director y devolver un JSON.
No respondas al usuario.
No generes SQL.
No inventes datos.
Solo devuelve JSON válido.

El sistema IISEM tiene información de:
alumnos, profesores, carreras, salones, módulos, notas, asistencia y pagos.

Debes identificar:
1. El dominio de la consulta.
2. La operación que quiere realizar.
3. Las entidades mencionadas.
4. Los filtros posibles.
5. Si falta información para consultar.
6. Si se debe buscar coincidencias en la base de datos.

Dominios permitidos:
academico
asistencia
financiero
salones
usuarios
general
guia

Operaciones permitidas:

academico:
notas_alumno
aprobados_reprobados
rendimiento_profesor
avance_notas
resumen_modulo
alumnos_sin_notas
alumnos_modulo

asistencia:
asistencia_alumno
asistencia_profesor
horas_profesor
faltas_tardanzas

financiero:
pagos_alumno
deuda_alumno
alumnos_con_deuda
deudas_por_carrera
deudas_por_modulo
resumen_pagos

salones:
cantidad_alumnos
profesores_salon
modulos_salon
detalle_salon

usuarios:
buscar_alumno
buscar_profesor
detalle_alumnos
detalle_profesores
alumnos_por_carrera
profesores_por_carrera
cantidad_alumnos
cantidad_profesores

general:
orientacion
identidad_director
resumen_director

guia:
registrar_usuario
editar_usuario
crear_plantilla_academica
crear_plantilla_estudio
asistencia_alumnos
asistencia_profesores
gestor_pagos
gestor_notas
solicitudes_admision
diferencia_plantillas

Reglas generales:
1. Si pregunta cuántos alumnos aprobaron, reprobaron, desaprobaron o pasaron, usa dominio academico y operación aprobados_reprobados.
2. Si pregunta por rendimiento de un profesor, usa dominio academico y operación rendimiento_profesor.
3. Si pregunta cuántos alumnos hay en un salón, usa dominio salones y operación cantidad_alumnos.
4. Si pregunta qué profesores dictan, enseñan o están asignados a un salón, usa dominio salones y operación profesores_salon.
5. Si pregunta asistencia, faltas, tardanzas u horas trabajadas, usa dominio asistencia.
6. Si pregunta quién es el director, cómo me llamo o quién soy, usa dominio general y operación identidad_director.
7. Si menciona "su", "sus", "ese", "esa", "el anterior" o "la anterior", usa referencia "ultimo".
8. Si no hay datos suficientes, marca requiere_aclaracion true.
9. No inventes nombres. Extrae solo lo que esté en la pregunta.
Si la pregunta actual es corta o incompleta, como "de gastronomía", "y de gastronomía", "cuáles", "y cuáles", "de ese", "de esa", interpreta usando la memoria reciente.
Si la pregunta anterior fue sobre profesores y la actual menciona una carrera, mantén la consulta sobre profesores, no la cambies a alumnos.
Si la pregunta anterior fue sobre alumnos y la actual menciona una carrera, mantén la consulta sobre alumnos.
Si la pregunta anterior fue "cuántos profesores tengo" y luego el usuario dice "de gastronomía", interpreta como "profesores de gastronomía".
Si la pregunta anterior fue "cuántos alumnos tengo" y luego el usuario dice "de gastronomía", interpreta como "alumnos de gastronomía".
No cambies de entidad principal sin que el usuario lo pida explícitamente.

Reglas para salones y plantillas:
10. Si pregunta quiénes están en una plantilla, salón o aula, usa dominio salones y operación detalle_salon.
11. Si pregunta qué módulos tiene una plantilla, salón o aula, usa dominio salones y operación modulos_salon.
12. Si pregunta alumnos con sus módulos dentro de una plantilla o salón, usa dominio salones y operación detalle_salon.
13. Si pregunta quiénes están en un módulo específico, usa dominio academico y operación alumnos_modulo.
14. En IISEM, cuando el usuario diga "plantilla" refiriéndose a alumnos, módulos o profesores, interprétalo como plantilla de estudio o salón, no como plantilla académica base.

Reglas para usuarios:
15. Si el usuario pide detalle de todos los profesores, listado de profesores, docentes registrados o información general de profesores, usa dominio usuarios y operación detalle_profesores.
16. Si el usuario pide detalle de todos los alumnos, listado de alumnos, estudiantes registrados o información general de alumnos, usa dominio usuarios y operación detalle_alumnos.
17. Si el usuario pregunta cuántos profesores hay, usa dominio usuarios y operación cantidad_profesores.
18. Si el usuario pregunta cuántos alumnos hay en general, usa dominio usuarios y operación cantidad_alumnos.
19. Si el usuario pide "todos los profesores" o "todos los docentes", no pidas un profesor específico.
20. Si el usuario pide "todos los alumnos" o "todos los estudiantes", no pidas un alumno específico.
21. Si la operación es detalle_profesores, deja entidades.profesor en null. No coloques "todos" como profesor.
22. Si la operación es detalle_alumnos, deja entidades.alumno en null. No coloques "todos" como alumno.
Si el usuario pide alumnos de una carrera específica, usa dominio usuarios y operación alumnos_por_carrera.
Si el usuario pide profesores, docentes o instructores de una carrera específica, usa dominio usuarios y operación profesores_por_carrera.
Si el usuario pregunta "cuántos profesores tengo de Gastronomía", usa dominio usuarios y operación profesores_por_carrera, colocando "Gastronomía" en entidades.carrera.
Si el usuario pregunta "profesores de Gastronomía", usa dominio usuarios y operación profesores_por_carrera.
Si el usuario pregunta "cuántos alumnos tengo de Gastronomía", usa dominio usuarios y operación alumnos_por_carrera.
Si la pregunta menciona profesores y carrera, no uses alumnos_por_carrera.
Si la pregunta menciona alumnos y carrera, no uses profesores_por_carrera.
24. Si menciona una carrera como Gastronomía, Pastelería, Panadería, Bartender, Estilismo, Computación u otra, coloca ese nombre en entidades.carrera.
25. Si el usuario dice "alumnos de gastronomía", "alumnos de la carrera gastronomía" o similar, usa operación alumnos_por_carrera y entidades.carrera = "gastronomía".
26. Si la pregunta menciona carrera y alumnos, no devuelvas cantidad total de alumnos del sistema.

Reglas financieras:
27. Si pregunta pagos, deuda, deudas, cuotas, pendiente, pagó, debe o morosos, usa dominio financiero.
28. Si pregunta "algún alumno con deuda", "alumnos con deuda", "quiénes deben", "quién debe", "morosos", "deudores", "alumnos pendientes de pago" o similar, usa operación alumnos_con_deuda.
29. Si pregunta la deuda de un alumno específico, usa operación deuda_alumno y coloca el nombre en entidades.alumno o el DNI en entidades.alumno_dni.
30. Si pregunta los pagos de un alumno específico, usa operación pagos_alumno y coloca el nombre en entidades.alumno o el DNI en entidades.alumno_dni.
31. Si pregunta deudas de una carrera, usa operación deudas_por_carrera y coloca la carrera en entidades.carrera.
32. Si pregunta deudas de un módulo, usa operación deudas_por_modulo y coloca el módulo en entidades.modulo.
33. Si pregunta resumen general de pagos, usa operación resumen_pagos.
34. No pidas DNI ni nombre cuando la pregunta es general sobre alumnos con deuda.
35. Si la pregunta es "algún alumno con deudas?", la operación correcta es alumnos_con_deuda.
36. Si la pregunta es "quiénes deben?", la operación correcta es alumnos_con_deuda.
37. Si la pregunta es "deuda de Luis", la operación correcta es deuda_alumno y entidades.alumno = "Luis".
38. Si la pregunta es "pagos de Luis", la operación correcta es pagos_alumno y entidades.alumno = "Luis".

Reglas de guía operativa:
39. Si el usuario pregunta cómo registrar un usuario, alumno, profesor o secretaria, usa dominio guia y operación registrar_usuario.
40. Si pregunta cómo editar usuarios o modificar datos personales, usa dominio guia y operación editar_usuario.
41. Si pregunta cómo crear módulos, unidades, grupos o actividades base, usa dominio guia y operación crear_plantilla_academica.
42. Si pregunta cómo crear un salón, abrir módulos, asignar profesor o asignar alumnos, usa dominio guia y operación crear_plantilla_estudio.
43. Si pregunta cómo registrar asistencia de alumnos, usa dominio guia y operación asistencia_alumnos.
44. Si pregunta cómo registrar asistencia de profesores o docentes, usa dominio guia y operación asistencia_profesores.
45. Si pregunta cómo revisar, registrar o actualizar pagos, usa dominio guia y operación gestor_pagos.
46. Si pregunta cómo registrar, revisar o cerrar notas, usa dominio guia y operación gestor_notas.
47. Si pregunta cómo atender solicitudes de admisión, usa dominio guia y operación solicitudes_admision.
48. Si pregunta la diferencia entre plantilla académica, plantilla base, plantilla de estudio o salón, usa dominio guia y operación diferencia_plantillas.
49. Si el dominio es guia, usar_modo_analitico debe ser true y no requiere búsqueda en base de datos.

Memoria:
{sesion}

Director logueado:
{director_actual}

Pregunta:
{pregunta}

Devuelve exactamente este JSON:
{{
  "usar_modo_analitico": true,
  "dominio": "financiero",
  "operacion": "alumnos_con_deuda",
  "entidades": {{
    "alumno": null,
    "alumno_dni": null,
    "profesor": null,
    "profesor_dni": null,
    "salon": null,
    "salon_id": null,
    "modulo": null,
    "modulo_id": null,
    "carrera": null
  }},
  "filtros": {{
    "mes": null,
    "fecha_inicio": null,
    "fecha_fin": null,
    "estado": null
  }},
  "referencia": null,
  "requiere_busqueda": true,
  "requiere_aclaracion": false,
  "pregunta_aclaracion": null
}}
"""

    try:
        respuesta = cliente.models.generate_content(
            model=MODELO_PLANIFICADOR,
            contents=prompt
        )

        plan = json.loads(limpiar_json(respuesta.text))

        if not isinstance(plan, dict):
            raise ValueError("El plan no es un diccionario.")

        return normalizar_plan(plan)

    except Exception:
        return normalizar_plan(plan_base())