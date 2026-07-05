from services.consultas.conexion_consultas import ejecutar_sql


def notas_alumno_por_dni(dni):
    sql = """
    SELECT
        p.name AS alumno,
        p.dni,
        c.nombre AS carrera,
        sc.name AS salon,
        sm.name AS modulo,
        su.name AS unidad,
        seg.name AS grupo,
        sei.name AS actividad,
        g.grade AS nota,
        g.status,
        g.observation
    FROM study_student_grades g
    INNER JOIN users u ON u.id = g.student_id
    LEFT JOIN user_profiles p ON p.user_id = u.id
    INNER JOIN study_modules sm ON sm.id = g.study_module_id
    INNER JOIN study_classrooms sc ON sc.id = sm.study_classroom_id
    INNER JOIN careers c ON c.id = sc.career_id
    LEFT JOIN study_units su ON su.id = g.study_unit_id
    LEFT JOIN study_evaluation_groups seg ON seg.id = g.study_evaluation_group_id
    LEFT JOIN study_evaluation_items sei ON sei.id = g.study_evaluation_item_id
    WHERE p.dni = %s
    ORDER BY sm.name, su.position, seg.position, sei.position
    """
    return ejecutar_sql(sql, (dni,))


def estado_notas_alumno_por_dni(dni):
    sql = """
    SELECT
        p.name AS alumno,
        p.dni,
        u.codigo_usuario,
        c.nombre AS carrera,
        sc.name AS salon,
        sm.id AS modulo_id,
        sm.name AS modulo,
        sm.status AS estado_modulo,
        sms.academic_status AS estado_academico,
        COUNT(DISTINCT sei.id) AS actividades,
        COUNT(DISTINCT g.id) AS notas_registradas,
        ROUND(AVG(g.grade), 2) AS promedio
    FROM study_module_students sms
    INNER JOIN users u ON u.id = sms.student_id
    LEFT JOIN user_profiles p ON p.user_id = u.id
    INNER JOIN study_modules sm ON sm.id = sms.study_module_id
    INNER JOIN study_classrooms sc ON sc.id = sm.study_classroom_id
    INNER JOIN careers c ON c.id = sc.career_id
    LEFT JOIN study_units su ON su.study_module_id = sm.id
    LEFT JOIN study_evaluation_groups seg ON seg.study_unit_id = su.id
    LEFT JOIN study_evaluation_items sei ON sei.study_evaluation_group_id = seg.id
    LEFT JOIN study_student_grades g 
        ON g.study_module_id = sm.id
        AND g.student_id = u.id
        AND g.study_evaluation_item_id = sei.id
    WHERE p.dni = %s
    GROUP BY
        p.name,
        p.dni,
        u.codigo_usuario,
        c.nombre,
        sc.name,
        sm.id,
        sm.name,
        sm.status,
        sms.academic_status
    ORDER BY c.nombre, sc.name, sm.name
    """
    return ejecutar_sql(sql, (dni,))


def resumen_notas_modulos():
    sql = """
    SELECT
        sm.id,
        sm.name AS modulo,
        sc.name AS salon,
        c.nombre AS carrera,
        COUNT(DISTINCT sms.student_id) AS alumnos,
        COUNT(DISTINCT sei.id) AS actividades,
        COUNT(g.id) AS notas_registradas,
        COUNT(DISTINCT sms.student_id) * COUNT(DISTINCT sei.id) AS notas_requeridas
    FROM study_modules sm
    INNER JOIN study_classrooms sc ON sc.id = sm.study_classroom_id
    INNER JOIN careers c ON c.id = sc.career_id
    LEFT JOIN study_module_students sms ON sms.study_module_id = sm.id
    LEFT JOIN study_units su ON su.study_module_id = sm.id
    LEFT JOIN study_evaluation_groups seg ON seg.study_unit_id = su.id
    LEFT JOIN study_evaluation_items sei ON sei.study_evaluation_group_id = seg.id
    LEFT JOIN study_student_grades g ON g.study_module_id = sm.id AND g.grade IS NOT NULL
    GROUP BY sm.id, sm.name, sc.name, c.nombre
    ORDER BY c.nombre, sc.name, sm.name
    LIMIT 10
    """
    return ejecutar_sql(sql)