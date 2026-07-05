ACCIONES_PERMITIDAS = [
    "alumno_buscar",
    "alumno_estado_general",
    "alumno_notas",
    "alumno_pagos",
    "alumno_asistencia",
    "alumno_horarios",

    "profesor_buscar",
    "profesor_modulos",
    "profesor_asistencia",
    "profesor_horarios",
    "carrera_listar",
    "carrera_detalle",

    "plantilla_listar",
    "plantilla_detalle",

    "salon_listar",
    "salon_detalle",

    "resumen_director",
    "resumen_pagos",
    "resumen_notas",

    "orientacion_general",

    "profesor_cantidad",
    "profesor_por_salon",
    "profesor_por_modulo",
]


ACCIONES_BLOQUEADAS = [
    "eliminar_usuario",
    "eliminar_alumno",
    "eliminar_profesor",
    "eliminar_carrera",
    "borrar_notas",
    "borrar_pagos",
    "mostrar_passwords",
    "mostrar_api_key",
    "consultar_env",
    "generar_sql_libre",
    "modificar_base_directamente"
]


def accion_permitida(accion):
    return accion in ACCIONES_PERMITIDAS


def accion_bloqueada(accion):
    return accion in ACCIONES_BLOQUEADAS