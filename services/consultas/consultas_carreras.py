from services.consultas.conexion_consultas import ejecutar_sql


def listar_carreras():
    sql = """
    SELECT
        c.id,
        c.nombre,
        c.estado,
        COUNT(DISTINCT sc.id) AS salones,
        COUNT(DISTINCT sms.student_id) AS alumnos
    FROM careers c
    LEFT JOIN study_classrooms sc ON sc.career_id = c.id
    LEFT JOIN study_modules sm ON sm.study_classroom_id = sc.id
    LEFT JOIN study_module_students sms ON sms.study_module_id = sm.id
    GROUP BY c.id, c.nombre, c.estado
    ORDER BY c.nombre
    """
    return ejecutar_sql(sql)