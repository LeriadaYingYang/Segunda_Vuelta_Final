from services.consultas.conexion_consultas import ejecutar_sql


def buscar_profesor_por_dni(dni):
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
    WHERE u.role = 'profesor' AND p.dni = %s
    LIMIT 1
    """
    return ejecutar_sql(sql, (dni,), uno=True)


def buscar_profesores_por_nombre(nombre):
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
    WHERE u.role = 'profesor' AND p.name LIKE %s
    ORDER BY p.name
    LIMIT 10
    """
    return ejecutar_sql(sql, (f"%{nombre}%",))


def cantidad_profesores():
    sql = """
    SELECT
        COUNT(*) AS total_profesores
    FROM users
    WHERE role = 'profesor'
    """
    return ejecutar_sql(sql, uno=True)


def profesores_por_salon(nombre_salon):
    sql = """
    SELECT
        p.name AS profesor,
        p.dni,
        u.codigo_usuario,
        c.nombre AS carrera,
        sc.name AS salon,
        sm.name AS modulo,
        sm.status AS estado_modulo,
        smp.status AS estado_asignacion
    FROM study_module_professors smp
    INNER JOIN users u ON u.id = smp.professor_id
    LEFT JOIN user_profiles p ON p.user_id = u.id
    INNER JOIN study_modules sm ON sm.id = smp.study_module_id
    INNER JOIN study_classrooms sc ON sc.id = sm.study_classroom_id
    INNER JOIN careers c ON c.id = sc.career_id
    WHERE sc.name LIKE %s
    ORDER BY sc.name, sm.name, p.name
    """
    return ejecutar_sql(sql, (f"%{nombre_salon}%",))


def profesores_por_modulo(nombre_modulo):
    sql = """
    SELECT
        p.name AS profesor,
        p.dni,
        u.codigo_usuario,
        c.nombre AS carrera,
        sc.name AS salon,
        sm.name AS modulo,
        sm.status AS estado_modulo,
        smp.status AS estado_asignacion
    FROM study_module_professors smp
    INNER JOIN users u ON u.id = smp.professor_id
    LEFT JOIN user_profiles p ON p.user_id = u.id
    INNER JOIN study_modules sm ON sm.id = smp.study_module_id
    INNER JOIN study_classrooms sc ON sc.id = sm.study_classroom_id
    INNER JOIN careers c ON c.id = sc.career_id
    WHERE sm.name LIKE %s
    ORDER BY sc.name, sm.name, p.name
    """
    return ejecutar_sql(sql, (f"%{nombre_modulo}%",))


def modulos_profesor_por_dni(dni):
    sql = """
    SELECT
        p.name AS profesor,
        p.dni,
        u.codigo_usuario,
        c.nombre AS carrera,
        sc.name AS salon,
        sm.name AS modulo,
        sm.status AS estado_modulo,
        smp.status AS estado_asignacion
    FROM study_module_professors smp
    INNER JOIN users u ON u.id = smp.professor_id
    LEFT JOIN user_profiles p ON p.user_id = u.id
    INNER JOIN study_modules sm ON sm.id = smp.study_module_id
    INNER JOIN study_classrooms sc ON sc.id = sm.study_classroom_id
    INNER JOIN careers c ON c.id = sc.career_id
    WHERE p.dni = %s
    ORDER BY c.nombre, sc.name, sm.name
    """
    return ejecutar_sql(sql, (dni,))