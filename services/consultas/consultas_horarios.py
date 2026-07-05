from services.consultas.conexion_consultas import ejecutar_sql


def horarios_alumno_por_dni(dni):
    sql = """
    SELECT
        p.name AS alumno,
        p.dni,
        c.nombre AS carrera,
        sc.name AS salon,
        sm.name AS modulo,
        sm.start_date,
        sm.end_date,
        sm.start_time,
        sm.end_time,
        sm.status AS estado_modulo
    FROM study_module_students sms
    INNER JOIN users u ON u.id = sms.student_id
    LEFT JOIN user_profiles p ON p.user_id = u.id
    INNER JOIN study_modules sm ON sm.id = sms.study_module_id
    INNER JOIN study_classrooms sc ON sc.id = sm.study_classroom_id
    INNER JOIN careers c ON c.id = sc.career_id
    WHERE p.dni = %s
    ORDER BY sm.start_date, sm.start_time
    """
    return ejecutar_sql(sql, (dni,))


def horarios_profesor_por_dni(dni):
    sql = """
    SELECT
        p.name AS profesor,
        p.dni,
        c.nombre AS carrera,
        sc.name AS salon,
        sm.name AS modulo,
        sm.start_date,
        sm.end_date,
        sm.start_time,
        sm.end_time,
        sm.status AS estado_modulo
    FROM study_module_professors smp
    INNER JOIN users u ON u.id = smp.professor_id
    LEFT JOIN user_profiles p ON p.user_id = u.id
    INNER JOIN study_modules sm ON sm.id = smp.study_module_id
    INNER JOIN study_classrooms sc ON sc.id = sm.study_classroom_id
    INNER JOIN careers c ON c.id = sc.career_id
    WHERE p.dni = %s
    ORDER BY sm.start_date, sm.start_time
    """
    return ejecutar_sql(sql, (dni,))