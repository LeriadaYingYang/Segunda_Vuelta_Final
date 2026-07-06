import os
import json
import re
from datetime import datetime
from uuid import uuid4


CARPETA_AUDITORIAS = os.path.join(
    os.getcwd(),
    "storage",
    "auditorias_chat"
)


def asegurar_carpeta_auditorias():
    os.makedirs(CARPETA_AUDITORIAS, exist_ok=True)


def convertir_a_json_seguro(valor):
    try:
        json.dumps(valor, ensure_ascii=False)
        return valor
    except Exception:
        return str(valor)


def limpiar_texto_archivo(texto):
    if not texto:
        return "CONSULTA_GENERAL"

    texto = texto.upper()
    texto = texto.replace("Á", "A").replace("É", "E").replace("Í", "I").replace("Ó", "O").replace("Ú", "U").replace("Ñ", "N")
    texto = re.sub(r"[^A-Z0-9]+", "_", texto)
    texto = texto.strip("_")

    if not texto:
        return "CONSULTA_GENERAL"

    return texto[:60]


def obtener_numero_auditoria():
    asegurar_carpeta_auditorias()

    archivos = [
        archivo for archivo in os.listdir(CARPETA_AUDITORIAS)
        if archivo.endswith(".json") and archivo.startswith("AUDITORIA_")
    ]

    return len(archivos) + 1


def obtener_titulo_auditoria(plan_analitico=None, pregunta=None, origen=None):
    if origen == "error":
        return "ERROR_INTERNO"

    if isinstance(plan_analitico, dict):
        dominio = plan_analitico.get("dominio")
        operacion = plan_analitico.get("operacion")
        entidades = plan_analitico.get("entidades") or {}

        carrera = entidades.get("carrera")
        alumno = entidades.get("alumno")
        profesor = entidades.get("profesor")
        salon = entidades.get("salon")
        modulo = entidades.get("modulo")

        partes = []

        if dominio:
            partes.append(str(dominio))

        if operacion:
            partes.append(str(operacion))

        if carrera:
            partes.append(str(carrera))

        elif alumno:
            partes.append(str(alumno))

        elif profesor:
            partes.append(str(profesor))

        elif salon:
            partes.append(str(salon))

        elif modulo:
            partes.append(str(modulo))

        if partes:
            return limpiar_texto_archivo("_".join(partes))

    return limpiar_texto_archivo(pregunta)


def guardar_auditoria_chat(
    session_id=None,
    director_id=None,
    pregunta=None,
    director_actual=None,
    sesion=None,
    plan_analitico=None,
    datos_consultados=None,
    respuesta=None,
    origen=None,
    error=None
):
    asegurar_carpeta_auditorias()

    fecha_actual = datetime.now()
    numero = obtener_numero_auditoria()
    titulo = obtener_titulo_auditoria(
        plan_analitico=plan_analitico,
        pregunta=pregunta,
        origen=origen
    )

    auditoria = {
        "numero_auditoria": numero,
        "codigo_auditoria": f"AUD-{numero:03d}",
        "titulo": titulo,

        "id": str(uuid4()),
        "fecha": fecha_actual.strftime("%Y-%m-%d"),
        "hora": fecha_actual.strftime("%H:%M:%S"),
        "timestamp": fecha_actual.isoformat(),

        "session_id": session_id,
        "director_id": director_id,

        "pregunta": pregunta,
        "respuesta": respuesta,

        "origen": origen,

        "director_actual": convertir_a_json_seguro(director_actual),
        "plan_analitico": convertir_a_json_seguro(plan_analitico),
        "datos_consultados": convertir_a_json_seguro(datos_consultados),

        "memoria_resumida": {
            "ultimo_usuario": sesion.get("ultimo_usuario") if isinstance(sesion, dict) else None,
            "ultimo_alumno": sesion.get("ultimo_alumno") if isinstance(sesion, dict) else None,
            "ultimo_profesor": sesion.get("ultimo_profesor") if isinstance(sesion, dict) else None,
            "ultimo_dni": sesion.get("ultimo_dni") if isinstance(sesion, dict) else None,
            "ultimo_dominio": sesion.get("ultimo_dominio") if isinstance(sesion, dict) else None,
            "ultima_operacion": sesion.get("ultima_operacion") if isinstance(sesion, dict) else None,
            "ultima_entidad_consultada": sesion.get("ultima_entidad_consultada") if isinstance(sesion, dict) else None,
        },

        "error": str(error) if error else None
    }

    nombre_archivo = (
        f"AUDITORIA_{numero:03d}_"
        f"{titulo}_"
        f"{fecha_actual.strftime('%Y%m%d_%H%M%S')}.json"
    )

    ruta_archivo = os.path.join(CARPETA_AUDITORIAS, nombre_archivo)

    with open(ruta_archivo, "w", encoding="utf-8") as archivo:
        json.dump(auditoria, archivo, ensure_ascii=False, indent=4)

    return ruta_archivo