from services.consultas.conexion_consultas import ejecutar_sql


def asistencia_alumno_por_dni(dni):
    sql = """
    SELECT
        p.name AS alumno,
        p.dni,
        c.nombre AS carrera,
        sc.name AS salon,
        sm.name AS modulo,
        MIN(sas.session_date) AS primera_fecha,
        MAX(sas.session_date) AS ultima_fecha,
        COUNT(DISTINCT sas.id) AS total_sesiones,
        SUM(CASE WHEN sa.status = 'presente' THEN 1 ELSE 0 END) AS presentes,
        SUM(CASE WHEN sa.status = 'tardanza' THEN 1 ELSE 0 END) AS tardanzas,
        SUM(CASE WHEN sa.status = 'falta' THEN 1 ELSE 0 END) AS faltas,
        SUM(CASE WHEN sa.status = 'justificado' THEN 1 ELSE 0 END) AS justificadas,
        SUM(CASE WHEN sa.status IS NULL THEN 1 ELSE 0 END) AS sin_registro
    FROM study_module_students sms
    INNER JOIN users u ON u.id = sms.student_id
    LEFT JOIN user_profiles p ON p.user_id = u.id
    INNER JOIN study_modules sm ON sm.id = sms.study_module_id
    INNER JOIN study_classrooms sc ON sc.id = sm.study_classroom_id
    INNER JOIN careers c ON c.id = sc.career_id
    LEFT JOIN study_attendance_sessions sas ON sas.study_module_id = sm.id
    LEFT JOIN study_student_attendances sa
        ON sa.study_attendance_session_id = sas.id
        AND sa.student_id = u.id
    WHERE p.dni = %s
    GROUP BY
        p.name,
        p.dni,
        c.nombre,
        sc.name,
        sm.name
    ORDER BY primera_fecha ASC
    """
    return ejecutar_sql(sql, (dni,))


def asistencia_detalle_alumno_por_dni(dni, mes=None):
    sql = """
    SELECT
        p.name AS alumno,
        p.dni,
        c.nombre AS carrera,
        sc.name AS salon,
        sm.name AS modulo,
        sas.session_date,
        COALESCE(sa.status, 'sin registro') AS asistencia,
        sa.arrival_time,
        sa.observation
    FROM study_module_students sms
    INNER JOIN users u ON u.id = sms.student_id
    LEFT JOIN user_profiles p ON p.user_id = u.id
    INNER JOIN study_modules sm ON sm.id = sms.study_module_id
    INNER JOIN study_classrooms sc ON sc.id = sm.study_classroom_id
    INNER JOIN careers c ON c.id = sc.career_id
    LEFT JOIN study_attendance_sessions sas ON sas.study_module_id = sm.id
    LEFT JOIN study_student_attendances sa
        ON sa.study_attendance_session_id = sas.id
        AND sa.student_id = u.id
    WHERE p.dni = %s
    """

    params = [dni]

    if mes:
        sql += " AND MONTH(sas.session_date) = %s "
        params.append(mes)

    sql += " ORDER BY sas.session_date ASC "

    return ejecutar_sql(sql, tuple(params))


def asistencia_profesor_por_dni(dni):
    sql = """
    SELECT
        p.name AS profesor,
        p.dni,
        u.codigo_usuario,
        c.nombre AS carrera,
        sc.name AS salon,
        sm.name AS modulo,
        MIN(sas.session_date) AS primera_fecha,
        MAX(sas.session_date) AS ultima_fecha,
        COUNT(DISTINCT sas.id) AS total_sesiones,
        SUM(CASE WHEN spa.status = 'presente' THEN 1 ELSE 0 END) AS presentes,
        SUM(CASE WHEN spa.status = 'tardanza' THEN 1 ELSE 0 END) AS tardanzas,
        SUM(CASE WHEN spa.status = 'falta' THEN 1 ELSE 0 END) AS faltas,
        SUM(CASE WHEN spa.status = 'justificado' THEN 1 ELSE 0 END) AS justificadas,
        SUM(CASE WHEN spa.status IS NULL THEN 1 ELSE 0 END) AS sin_registro,
        FORMAT(COALESCE(SUM(spa.teaching_hours), 0), 2) AS total_horas
    FROM study_module_professors smp
    INNER JOIN users u ON u.id = smp.professor_id
    LEFT JOIN user_profiles p ON p.user_id = u.id
    INNER JOIN study_modules sm ON sm.id = smp.study_module_id
    INNER JOIN study_classrooms sc ON sc.id = sm.study_classroom_id
    INNER JOIN careers c ON c.id = sc.career_id
    LEFT JOIN study_attendance_sessions sas ON sas.study_module_id = sm.id
    LEFT JOIN study_professor_attendances spa
        ON spa.study_attendance_session_id = sas.id
        AND spa.professor_id = u.id
    WHERE p.dni = %s
    GROUP BY
        p.name,
        p.dni,
        u.codigo_usuario,
        c.nombre,
        sc.name,
        sm.name
    ORDER BY primera_fecha ASC
    """
    return ejecutar_sql(sql, (dni,))


def asistencia_detalle_profesor_por_dni(dni, mes=None):
    sql = """
    SELECT
        p.name AS profesor,
        p.dni,
        u.codigo_usuario,
        c.nombre AS carrera,
        sc.name AS salon,
        sm.name AS modulo,
        sas.session_date,
        sas.start_time,
        sas.end_time,
        COALESCE(spa.status, 'sin registro') AS asistencia,
        spa.check_in_time,
        spa.check_out_time,
        FORMAT(COALESCE(spa.teaching_hours, 0), 2) AS teaching_hours,
        spa.observation
    FROM study_module_professors smp
    INNER JOIN users u ON u.id = smp.professor_id
    LEFT JOIN user_profiles p ON p.user_id = u.id
    INNER JOIN study_modules sm ON sm.id = smp.study_module_id
    INNER JOIN study_classrooms sc ON sc.id = sm.study_classroom_id
    INNER JOIN careers c ON c.id = sc.career_id
    LEFT JOIN study_attendance_sessions sas ON sas.study_module_id = sm.id
    LEFT JOIN study_professor_attendances spa
        ON spa.study_attendance_session_id = sas.id
        AND spa.professor_id = u.id
    WHERE p.dni = %s
    """

    params = [dni]

    if mes:
        sql += " AND MONTH(sas.session_date) = %s "
        params.append(mes)

    sql += " ORDER BY sas.session_date ASC "

    return ejecutar_sql(sql, tuple(params))