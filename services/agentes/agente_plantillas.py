from services.consultas.consultas_plantillas import listar_plantillas


def ejecutar(intent, sesion):
    accion = intent.get("accion")

    if accion == "plantilla_listar":
        return listar_plantillas()

    return None