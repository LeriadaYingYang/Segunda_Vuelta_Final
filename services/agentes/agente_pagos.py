from services.agentes.agente_alumnos import resolver_alumno
from services.consultas.consultas_pagos import (
    pagos_por_dni,
    resumen_pagos,
    detalle_pagos_por_finanza,
)


def ejecutar(intent, sesion):
    accion = intent.get("accion")

    if accion == "alumno_pagos":
        dni, alumno = resolver_alumno(intent, sesion)

        if not dni:
            return None

        pagos = pagos_por_dni(dni)

        for pago in pagos:
            pago["detalle_cronograma"] = detalle_pagos_por_finanza(
                pago["finance_id"]
            )

        return {
            "alumno": alumno,
            "pagos": pagos
        }

    if accion == "resumen_pagos":
        return resumen_pagos()

    return None