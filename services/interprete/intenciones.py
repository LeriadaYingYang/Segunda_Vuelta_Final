import re


def extraer_dni(texto):
    match = re.search(r"\b\d{8}\b", texto)
    return match.group(0) if match else None

def extraer_mes(texto):
    texto = limpiar_texto(texto)

    meses = {
        "enero": 1,
        "febrero": 2,
        "marzo": 3,
        "abril": 4,
        "mayo": 5,
        "junio": 6,
        "julio": 7,
        "agosto": 8,
        "septiembre": 9,
        "setiembre": 9,
        "octubre": 10,
        "noviembre": 11,
        "diciembre": 12
    }

    for nombre_mes, numero_mes in meses.items():
        if nombre_mes in texto:
            return numero_mes

    match = re.search(r"\bmes\s+(\d{1,2})\b", texto)

    if match:
        mes = int(match.group(1))

        if 1 <= mes <= 12:
            return mes

    return None

def limpiar_texto(texto):
    return texto.lower().strip()


def contiene(texto, palabras):
    return any(palabra in texto for palabra in palabras)


def detectar_entidad(texto):
    texto = limpiar_texto(texto)

    if contiene(texto, ["alumno", "alumna", "estudiante"]):
        return "alumno"

    if contiene(texto, ["profesor", "profesora", "docente", "instructor", "instructora"]):
        return "profesor"

    if contiene(texto, ["carrera", "carreras"]):
        return "carrera"

    if contiene(texto, ["salon", "salón", "aula", "salones"]):
        return "salon"

    if contiene(texto, ["plantilla", "plantillas"]):
        return "plantilla"

    if contiene(texto, ["nota", "notas", "promedio", "calificación", "calificacion"]):
        return "nota"

    if contiene(texto, ["pago", "pagos", "deuda", "deudas", "cuota", "cuotas", "debe"]):
        return "pago"

    if contiene(texto, ["asistencia", "asistencias", "falta", "faltas", "tardanza", "tardanzas"]):
        return "asistencia"

    if contiene(texto, ["resumen", "dashboard", "panel", "estadística", "estadisticas"]):
        return "estadistica"

    return None


def detectar_referencia(texto):
    texto = limpiar_texto(texto)

    referencias = [
        "su ",
        "sus ",
        "ese alumno",
        "esa alumna",
        "ese profesor",
        "esa profesora",
        "el anterior",
        "la anterior",
        "mismo alumno",
        "misma alumna",
        "mismo profesor",
        "misma profesora"
    ]

    if contiene(texto, referencias):
        return "ultimo"

    return None


def extraer_nombre(texto):
    texto = limpiar_texto(texto)

    patrones = [
        r"nombre de ([a-záéíóúñ0-9\s]+)",
        r"llamado ([a-záéíóúñ0-9\s]+)",
        r"llamada ([a-záéíóúñ0-9\s]+)",
        r"se llama ([a-záéíóúñ0-9\s]+)",
        r"buscar a ([a-záéíóúñ0-9\s]+)",
        r"busca a ([a-záéíóúñ0-9\s]+)",
        r"buscar ([a-záéíóúñ0-9\s]+)",
        r"busca ([a-záéíóúñ0-9\s]+)",
        r"del alumno ([a-záéíóúñ0-9\s]+)",
        r"de la alumna ([a-záéíóúñ0-9\s]+)",
        r"del profesor ([a-záéíóúñ0-9\s]+)",
        r"de la profesora ([a-záéíóúñ0-9\s]+)"
    ]

    for patron in patrones:
        match = re.search(patron, texto)

        if match:
            nombre = match.group(1).strip()

            cortes = [
                " en pagos",
                " en notas",
                " en asistencia",
                " sus notas",
                " sus pagos",
                " sus asistencias",
                " sus faltas",
                " por dni",
                " activo",
                " inactivo"
            ]

            for corte in cortes:
                nombre = nombre.replace(corte, "")

            return nombre.strip()

    return None

def detectar_accion_basica(texto, entidad):
    texto = limpiar_texto(texto)

    if contiene(texto, ["cuantos alumnos", "cuántos alumnos", "total alumnos", "cantidad de alumnos"]):
        return "resumen_director"

    if contiene(texto, ["cuantos profesores", "cuántos profesores", "total profesores", "cantidad de profesores"]):
        return "resumen_director"

    if contiene(texto, ["resumen", "dashboard", "panel", "inicio", "general"]):
        return "resumen_director"

    if contiene(texto, ["nota", "notas", "promedio", "calificación", "calificacion"]):
        return "alumno_notas"

    if contiene(texto, ["pago", "pagos", "deuda", "deudas", "cuota", "cuotas", "debe"]):
        return "alumno_pagos"

    if contiene(texto, [
    "horas trabajadas",
    "horas dictadas",
    "horas asistidas",
    "cuantas horas",
    "cuántas horas",
    "hora trabajada",
    "hora dictada"
]):
        return "profesor_asistencia"

    if contiene(texto, ["asistencia", "asistencias", "falta", "faltas", "tardanza", "tardanzas"]):
        if entidad == "profesor":
            return "profesor_asistencia"

        if entidad == "alumno":
            return "alumno_asistencia"

        return "orientacion_general"

    if contiene(texto, ["horario", "horarios"]):
        if entidad == "profesor":
            return "profesor_horarios"
        return "alumno_horarios"

    if entidad == "alumno":
        return "alumno_buscar"

    if entidad == "profesor":
        return "profesor_buscar"

    if entidad == "carrera":
        return "carrera_listar"

    if entidad == "salon":
        return "salon_listar"

    if entidad == "plantilla":
        return "plantilla_listar"

    return "orientacion_general"

def detectar_intencion_basica(pregunta):
    texto = limpiar_texto(pregunta)
    dni = extraer_dni(texto)
    nombre = extraer_nombre(texto)
    entidad = detectar_entidad(texto)
    referencia = detectar_referencia(texto)
    mes = extraer_mes(texto)

    if contiene(texto, ["eliminar", "borrar", "contraseña", "password", "api key", ".env", "modificar base"]):
        return {
            "accion": "orientacion_general",
            "entidad": entidad,
            "nombre": nombre,
            "dni": dni,
            "referencia": referencia,
            "mes": mes,
            "bloqueado": True,
            "motivo": "Acción no permitida por seguridad."
        }

    accion = detectar_accion_basica(texto, entidad)

    return {
        "accion": accion,
        "entidad": entidad,
        "nombre": nombre,
        "dni": dni,
        "referencia": referencia,
        "mes": mes,
        "bloqueado": False,
        "motivo": None
    }