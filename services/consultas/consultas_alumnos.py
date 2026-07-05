from services.consultas.conexion_consultas import ejecutar_sql


def buscar_alumno_por_dni(dni):
    sql = """
    SELECT
        u.id,
        u.codigo_usuario,
        u.role,
        u.access_status,
        u.user_status,
        p.name,
        p.dni,
        p.personal_email,
        p.phone,
        p.especialidad
    FROM users u
    LEFT JOIN user_profiles p ON p.user_id = u.id
    WHERE u.role = 'alumno' AND p.dni = %s
    LIMIT 1
    """
    return ejecutar_sql(sql, (dni,), uno=True)


def buscar_alumnos_por_nombre(nombre):
    sql = """
    SELECT
        u.id,
        u.codigo_usuario,
        u.role,
        u.access_status,
        u.user_status,
        p.name,
        p.dni,
        p.personal_email,
        p.phone,
        p.especialidad
    FROM users u
    LEFT JOIN user_profiles p ON p.user_id = u.id
    WHERE u.role = 'alumno' AND p.name LIKE %s
    ORDER BY p.name
    LIMIT 10
    """
    return ejecutar_sql(sql, (f"%{nombre}%",))


def estado_general_alumno(dni):
    sql = """
    SELECT
        p.name AS alumno,
        p.dni,
        u.codigo_usuario,
        c.nombre AS carrera,
        sc.name AS salon,
        sm.name AS modulo,
        sms.academic_status,
        f.final_amount,
        f.paid_amount,
        f.debt_amount,
        f.financial_status
    FROM study_module_students sms
    INNER JOIN users u ON u.id = sms.student_id
    LEFT JOIN user_profiles p ON p.user_id = u.id
    INNER JOIN study_modules sm ON sm.id = sms.study_module_id
    INNER JOIN study_classrooms sc ON sc.id = sm.study_classroom_id
    INNER JOIN careers c ON c.id = sc.career_id
    LEFT JOIN study_module_finances f 
        ON f.study_module_id = sm.id AND f.student_id = u.id
    WHERE p.dni = %s
    ORDER BY c.nombre, sc.name, sm.name
    """
    return ejecutar_sql(sql, (dni,))