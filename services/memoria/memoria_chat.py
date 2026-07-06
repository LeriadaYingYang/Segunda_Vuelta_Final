import time

SESIONES = {}

TIEMPO_EXPIRACION = 5 * 60
MAX_MENSAJES = 20


def crear_sesion_vacia():
    return {
        "ultima_actividad": time.time(),
        "mensajes": [],

        "ultimo_usuario": None,
        "ultimo_alumno": None,
        "ultimo_profesor": None,
        "ultimo_dni": None,

        "ultima_accion": None,
        "ultima_entidad": None,

        "ultimo_contexto": {
            "entidad": None,
            "accion": None,
            "nombre": None,
            "dni": None,
            "referencia": None
        },

        "opciones_pendientes": None,
        "consulta_pendiente": None,
        "ultimo_plan_analitico": None,
        "ultimo_dominio": None,
        "ultima_operacion": None,
        "ultima_entidad_consultada": None,
    }


def obtener_sesion(session_id="director"):
    ahora = time.time()

    if session_id not in SESIONES:
        SESIONES[session_id] = crear_sesion_vacia()

    sesion = SESIONES[session_id]

    if ahora - sesion["ultima_actividad"] > TIEMPO_EXPIRACION:
        SESIONES[session_id] = crear_sesion_vacia()

    SESIONES[session_id]["ultima_actividad"] = ahora
    return SESIONES[session_id]


def guardar_mensaje(session_id, rol, texto):
    sesion = obtener_sesion(session_id)

    sesion["mensajes"].append({
        "rol": rol,
        "texto": texto
    })

    if len(sesion["mensajes"]) > MAX_MENSAJES:
        sesion["mensajes"] = sesion["mensajes"][-MAX_MENSAJES:]


def obtener_mensajes(session_id):
    sesion = obtener_sesion(session_id)
    return sesion.get("mensajes", [])


def guardar_contexto(session_id, intent):
    sesion = obtener_sesion(session_id)

    accion = intent.get("accion")
    entidad = intent.get("entidad")

    sesion["ultima_accion"] = accion
    sesion["ultima_entidad"] = entidad

    sesion["ultimo_contexto"] = {
        "entidad": entidad,
        "accion": accion,
        "nombre": intent.get("nombre"),
        "dni": intent.get("dni"),
        "referencia": intent.get("referencia")
    }


def guardar_ultimo_usuario(session_id, usuario):
    sesion = obtener_sesion(session_id)

    if not usuario:
        return

    if isinstance(usuario, list):
        if len(usuario) == 0:
            return
        usuario = usuario[0]

    if not isinstance(usuario, dict):
        return

    sesion["ultimo_usuario"] = usuario

    dni = usuario.get("dni")
    role = usuario.get("role")

    if dni:
        sesion["ultimo_dni"] = dni

    if role == "alumno":
        sesion["ultimo_alumno"] = usuario

    if role == "profesor":
        sesion["ultimo_profesor"] = usuario


def guardar_ultimo_alumno(session_id, alumno):
    if alumno:
        alumno["role"] = alumno.get("role") or "alumno"
        guardar_ultimo_usuario(session_id, alumno)


def guardar_ultimo_profesor(session_id, profesor):
    if profesor:
        profesor["role"] = profesor.get("role") or "profesor"
        guardar_ultimo_usuario(session_id, profesor)


def obtener_ultimo_usuario(session_id):
    sesion = obtener_sesion(session_id)
    return sesion.get("ultimo_usuario")


def obtener_ultimo_alumno(session_id):
    sesion = obtener_sesion(session_id)
    return sesion.get("ultimo_alumno")


def obtener_ultimo_profesor(session_id):
    sesion = obtener_sesion(session_id)
    return sesion.get("ultimo_profesor")


def obtener_ultimo_dni(session_id):
    sesion = obtener_sesion(session_id)
    return sesion.get("ultimo_dni")


def guardar_opciones(session_id, tipo, opciones, intent_original=None):
    sesion = obtener_sesion(session_id)

    sesion["opciones_pendientes"] = {
        "tipo": tipo,
        "opciones": opciones or [],
        "intent_original": intent_original
    }

def obtener_opciones(session_id):
    sesion = obtener_sesion(session_id)
    return sesion.get("opciones_pendientes")


def limpiar_opciones(session_id):
    sesion = obtener_sesion(session_id)
    sesion["opciones_pendientes"] = None


def limpiar_sesion(session_id):
    SESIONES[session_id] = crear_sesion_vacia()


def limpiar_todas_las_sesiones():
    SESIONES.clear()

def guardar_consulta_pendiente(session_id, intent, mensaje=None):
    sesion = obtener_sesion(session_id)

    sesion["consulta_pendiente"] = {
        "intent": intent,
        "mensaje": mensaje
    }


def obtener_consulta_pendiente(session_id):
    sesion = obtener_sesion(session_id)
    return sesion.get("consulta_pendiente")


def limpiar_consulta_pendiente(session_id):
    sesion = obtener_sesion(session_id)
    sesion["consulta_pendiente"] = None

def guardar_plan_analitico(session_id, plan):
    sesion = obtener_sesion(session_id)

    if not isinstance(plan, dict):
        return

    sesion["ultimo_plan_analitico"] = plan
    sesion["ultimo_dominio"] = plan.get("dominio")
    sesion["ultima_operacion"] = plan.get("operacion")

    entidades = plan.get("entidades") or {}

    if entidades.get("alumno"):
        sesion["ultima_entidad_consultada"] = "alumno"

    elif entidades.get("profesor"):
        sesion["ultima_entidad_consultada"] = "profesor"

    elif entidades.get("carrera"):
        sesion["ultima_entidad_consultada"] = "carrera"

    elif entidades.get("salon"):
        sesion["ultima_entidad_consultada"] = "salon"

    elif entidades.get("modulo"):
        sesion["ultima_entidad_consultada"] = "modulo"


def obtener_ultimo_plan_analitico(session_id):
    sesion = obtener_sesion(session_id)
    return sesion.get("ultimo_plan_analitico")