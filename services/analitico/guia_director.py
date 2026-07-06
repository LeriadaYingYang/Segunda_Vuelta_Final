GUIAS_DIRECTOR = {
    "registrar_usuario": {
        "titulo": "Registrar usuario pendiente",
        "modulo": "Gestión de Personal",
        "ruta_visual": "Menú lateral > Gestión de Personal > Registrar usuario",
        "descripcion": "Permite registrar alumnos, profesores o secretarias. El registro queda pendiente de activación para Admin System.",
        "pasos": [
            "Ingresar al menú lateral Gestión de Personal.",
            "Presionar el botón Registrar usuario.",
            "Completar los datos personales: nombre completo, correo personal, DNI, ubicación, fecha de nacimiento, sexo, grado de instrucción, teléfono y dirección.",
            "Seleccionar el rol del usuario: Secretaria, Profesor o Alumno.",
            "Si el rol es Profesor o Alumno, seleccionar o registrar su especialidad o carrera técnica según corresponda.",
            "Revisar el código institucional asignado automáticamente.",
            "Presionar Guardar Registro.",
            "El usuario quedará con acceso pendiente. Admin System completará la activación posteriormente."
        ],
        "advertencias": [
            "El director no asigna contraseña temporal.",
            "El director no configura autenticación 2FA.",
            "El correo institucional no se completa en esta pantalla.",
            "El DNI y correo personal no deben repetirse."
        ]
    },

    "editar_usuario": {
        "titulo": "Editar usuario registrado",
        "modulo": "Gestión de Personal",
        "ruta_visual": "Menú lateral > Gestión de Personal > Editar",
        "descripcion": "Permite corregir o actualizar datos personales y académicos del usuario registrado.",
        "pasos": [
            "Ingresar al menú Gestión de Personal.",
            "Buscar al usuario por nombre, DNI, código o celular.",
            "Presionar el botón Editar en la fila del usuario.",
            "Modificar los datos permitidos.",
            "Guardar los cambios."
        ],
        "advertencias": [
            "No se debe usar esta opción para activar cuentas.",
            "La activación de acceso corresponde a Admin System."
        ]
    },

    "crear_plantilla_academica": {
        "titulo": "Crear plantilla académica base",
        "modulo": "Gestor Plantilla",
        "ruta_visual": "Menú lateral > Gestor Plantilla > Crear plantilla",
        "descripcion": "Permite crear una estructura académica base con carrera, módulos, unidades, grupos de evaluación y actividades.",
        "pasos": [
            "Ingresar al menú Gestor Plantilla.",
            "Presionar Crear plantilla o Nueva plantilla.",
            "Seleccionar la carrera técnica.",
            "Escribir el nombre de la plantilla.",
            "Asignar código de plantilla, descripción y estado.",
            "Completar reglas académicas base como ciclo académico, periodo, condición académica, nota mínima aprobatoria, escala de evaluación, tipo de redondeo, créditos y horas.",
            "Agregar módulos usando el botón Agregar módulo.",
            "Dentro de cada módulo, agregar unidades.",
            "Dentro de cada unidad, agregar grupos de evaluación.",
            "Dentro de cada grupo, agregar actividades o ítems de evaluación.",
            "Guardar la plantilla completa."
        ],
        "advertencias": [
            "La plantilla académica base no tiene alumnos reales.",
            "La plantilla académica base sirve como modelo para crear salones o plantillas de estudio.",
            "Si una plantilla ya fue usada en una plantilla de estudio, no conviene modificar su estructura base sin revisar restricciones."
        ]
    },

    "crear_plantilla_estudio": {
        "titulo": "Crear plantilla de estudio o salón",
        "modulo": "Plantilla de Estudio",
        "ruta_visual": "Menú lateral > Plantilla de Estudio > Crear plantilla de estudio",
        "descripcion": "Permite crear un salón real a partir de una plantilla académica base, asignando módulos, profesor, alumnos, horarios y pagos.",
        "pasos": [
            "Ingresar al menú Plantilla de Estudio.",
            "Presionar Crear plantilla de estudio.",
            "Seleccionar la carrera técnica.",
            "Seleccionar la plantilla académica base.",
            "Escribir el nombre del salón.",
            "Seleccionar turno, modalidad, fecha de inicio, fecha de fin, cupo máximo y tipo de apertura.",
            "Configurar los días de clase y horario general.",
            "Seleccionar los módulos que se abrirán desde la plantilla base.",
            "Asignar el profesor responsable.",
            "Seleccionar los alumnos que pertenecerán al salón.",
            "Configurar matrícula, monto por cuota, cantidad de cuotas, fechas de pago, montos extras y observaciones.",
            "Presionar Crear plantilla."
        ],
        "advertencias": [
            "Los alumnos no pertenecen directamente a la plantilla académica base.",
            "Los alumnos pertenecen a módulos de la plantilla de estudio o salón.",
            "No se debe superar el cupo máximo del salón.",
            "No se deben repetir alumnos en módulos que ya aprobaron dentro de la misma carrera."
        ]
    },

    "asistencia_alumnos": {
        "titulo": "Registrar asistencia de alumnos",
        "modulo": "Gestor de Asistencia",
        "ruta_visual": "Menú lateral > Gestor de Asistencia > Asistencia de Alumnos",
        "descripcion": "Permite registrar la asistencia de estudiantes por salón, módulo y fecha programada.",
        "pasos": [
            "Ingresar al menú Gestor de Asistencia.",
            "Seleccionar Asistencia de Alumnos.",
            "Elegir el salón disponible.",
            "Presionar Ver módulos.",
            "Seleccionar el módulo correspondiente.",
            "Elegir la fecha o sesión de asistencia.",
            "Marcar a cada alumno como presente, tardanza, falta o justificado.",
            "Guardar la asistencia.",
            "Cuando todas las sesiones estén listas, el módulo podrá pasar a estado finalizado según la lógica del sistema."
        ],
        "advertencias": [
            "La asistencia depende de las sesiones generadas por fecha y horario del salón.",
            "Si no aparece un salón o módulo, primero debe existir una plantilla de estudio creada.",
            "No se debe registrar asistencia en un módulo equivocado."
        ]
    },

    "asistencia_profesores": {
        "titulo": "Registrar asistencia de profesores",
        "modulo": "Gestor de Asistencia",
        "ruta_visual": "Menú lateral > Gestor de Asistencia > Asistencia de Profesores",
        "descripcion": "Permite controlar la asistencia docente por módulo, salón y fecha.",
        "pasos": [
            "Ingresar al menú Gestor de Asistencia.",
            "Seleccionar Asistencia de Profesores.",
            "Ubicar el módulo con profesor asignado.",
            "Presionar Ver fechas.",
            "Seleccionar la fecha de clase.",
            "Registrar estado de asistencia del profesor.",
            "Registrar hora de ingreso y hora de salida si corresponde.",
            "Verificar las horas dictadas.",
            "Guardar el registro."
        ],
        "advertencias": [
            "La asistencia docente depende de los módulos asignados en Plantilla de Estudio.",
            "Las horas dictadas deben corresponder al horario real registrado.",
            "Si un profesor no aparece, primero debe estar asignado a un módulo."
        ]
    },

    "gestor_pagos": {
        "titulo": "Gestionar pagos",
        "modulo": "Gestor de Pagos",
        "ruta_visual": "Menú lateral > Gestor de Pagos",
        "descripcion": "Permite revisar carreras, módulos, alumnos, cronogramas de pago, montos pagados y deudas.",
        "pasos": [
            "Ingresar al menú Gestor de Pagos.",
            "Seleccionar una carrera disponible.",
            "Revisar el resumen financiero de la carrera: salones, módulos, alumnos, monto total, pagado y deuda.",
            "Presionar Ver módulos.",
            "Elegir el módulo o salón que desea revisar.",
            "Presionar Ver alumnos.",
            "Abrir el cronograma del alumno si se desea ver el detalle.",
            "Actualizar el estado del pago cuando corresponda.",
            "Seleccionar método de pago si el sistema lo solicita.",
            "Guardar el cambio."
        ],
        "advertencias": [
            "Los pagos se generan desde la creación de la plantilla de estudio.",
            "La deuda se calcula según monto final, pagado y cronograma.",
            "Antes de modificar un pago, verificar que corresponda al alumno y módulo correcto."
        ]
    },

    "gestor_notas": {
        "titulo": "Gestionar notas",
        "modulo": "Gestor de Notas",
        "ruta_visual": "Menú lateral > Gestor de Notas",
        "descripcion": "Permite registrar, revisar y cerrar notas por módulo, unidad, grupo y actividad.",
        "pasos": [
            "Ingresar al menú Gestor de Notas.",
            "Filtrar por carrera, salón, módulo, búsqueda o estado si es necesario.",
            "Seleccionar el módulo que desea revisar.",
            "Ingresar al detalle de notas.",
            "Registrar notas por alumno según unidad, grupo de evaluación y actividad.",
            "Verificar que las notas estén entre 0 y 20.",
            "Guardar las notas.",
            "Revisar el avance del módulo y notas faltantes.",
            "Cerrar el módulo cuando todas las notas requeridas estén completas."
        ],
        "advertencias": [
            "Las notas deben estar entre 0 y 20.",
            "Si una nota ya existe, el sistema la actualiza y guarda historial.",
            "Si una nota es nueva, el sistema crea el registro y también el historial inicial.",
            "No se debe cerrar un módulo si faltan notas por registrar."
        ]
    },

    "solicitudes_admision": {
        "titulo": "Atender solicitudes de admisión",
        "modulo": "Solicitudes",
        "ruta_visual": "Menú lateral > Solicitudes",
        "descripcion": "Permite revisar solicitudes de admisión y marcarlas como atendidas.",
        "pasos": [
            "Ingresar al menú Solicitudes.",
            "Revisar las solicitudes nuevas.",
            "Abrir o verificar la información de la solicitud.",
            "Marcar la solicitud como atendida cuando corresponda.",
            "El sistema registrará el usuario que atendió y la fecha de atención."
        ],
        "advertencias": [
            "Marcar como atendida solo cuando la solicitud ya fue revisada.",
            "Este proceso no crea automáticamente un usuario si no está programado así en el sistema."
        ]
    },

    "diferencia_plantillas": {
        "titulo": "Diferencia entre Gestor Plantilla y Plantilla de Estudio",
        "modulo": "Gestor Plantilla y Plantilla de Estudio",
        "ruta_visual": "Menú lateral > Gestor Plantilla / Plantilla de Estudio",
        "descripcion": "Gestor Plantilla crea la estructura académica base. Plantilla de Estudio crea salones reales con alumnos, profesores, horarios y pagos.",
        "pasos": [
            "Usar Gestor Plantilla cuando se desea crear o revisar la estructura base de una carrera.",
            "Usar Plantilla de Estudio cuando se desea abrir un salón real.",
            "En Gestor Plantilla se definen módulos, unidades, grupos y actividades.",
            "En Plantilla de Estudio se seleccionan módulos, profesor, alumnos, horarios y pagos.",
            "Las notas, asistencias y pagos trabajan sobre la Plantilla de Estudio, no directamente sobre la plantilla base."
        ],
        "advertencias": [
            "La plantilla académica base no tiene alumnos.",
            "Los alumnos se asignan al crear la plantilla de estudio o salón.",
            "Si se consulta quiénes están en una plantilla, normalmente se debe buscar en salones o plantillas de estudio."
        ]
    }
}


def obtener_guia_operativa(operacion):
    guia = GUIAS_DIRECTOR.get(operacion)

    if not guia:
        return {
            "tipo_reporte": "guia_operativa",
            "titulo": "Guía no encontrada",
            "mensaje": "No tengo una guía específica para ese proceso. Indica si deseas ayuda con usuarios, plantillas, salones, asistencia, pagos o notas."
        }

    return {
        "tipo_reporte": "guia_operativa",
        "guia": guia
    }