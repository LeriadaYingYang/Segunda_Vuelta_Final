from services.consultas.consultas_carreras import listar_carreras


def ejecutar(intent, sesion):
    accion = intent.get("accion")

    if accion == "carrera_listar":
        return listar_carreras()

    return None