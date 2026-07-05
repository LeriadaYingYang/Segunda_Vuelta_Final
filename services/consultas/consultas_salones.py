from services.consultas.conexion_consultas import ejecutar_sql


def listar_salones():
    sql = """
    SELECT
        sc.id,
        sc.name,
        sc.status,
        sc.start_date,
        sc.end_date,
        c.nombre AS carrera,
        at.name AS plantilla,
        COUNT(DISTINCT sm.id) AS modulos,
        COUNT(DISTINCT sms.student_id) AS alumnos
    FROM study_classrooms sc
    INNER JOIN careers c ON c.id = sc.career_id
    INNER JOIN academic_templates at ON at.id = sc.academic_template_id
    LEFT JOIN study_modules sm ON sm.study_classroom_id = sc.id
    LEFT JOIN study_module_students sms ON sms.study_module_id = sm.id
    GROUP BY
        sc.id,
        sc.name,
        sc.status,
        sc.start_date,
        sc.end_date,
        c.nombre,
        at.name
    ORDER BY sc.id DESC
    LIMIT 10
    """
    return ejecutar_sql(sql)