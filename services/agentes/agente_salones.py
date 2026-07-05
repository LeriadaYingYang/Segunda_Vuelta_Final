from services.consultas.consultas_salones import listar_salones


def ejecutar(intent, sesion):
    accion = intent.get("accion")

    if accion == "salon_listar":
        return listar_salones()

    return None