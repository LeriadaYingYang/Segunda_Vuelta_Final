from services.consultas.conexion_consultas import ejecutar_sql


def buscar_salones_por_nombre(nombre):
    sql = """
    SELECT
        sc.id,
        sc.name AS salon,
        sc.status,
        c.nombre AS carrera
    FROM study_classrooms sc
    INNER JOIN careers c ON c.id = sc.career_id
    WHERE sc.name LIKE %s
    ORDER BY sc.name
    LIMIT 10
    """
    return ejecutar_sql(sql, (f"%{nombre}%",))


def buscar_modulos_por_nombre(nombre):
    sql = """
    SELECT
        sm.id,
        sm.name AS modulo,
        sc.name AS salon,
        c.nombre AS carrera,
        sm.status AS estado_modulo
    FROM study_modules sm
    INNER JOIN study_classrooms sc ON sc.id = sm.study_classroom_id
    INNER JOIN careers c ON c.id = sc.career_id
    WHERE sm.name LIKE %s
    ORDER BY sc.name, sm.name
    LIMIT 10
    """
    return ejecutar_sql(sql, (f"%{nombre}%",))


def cantidad_alumnos_por_salon_id(salon_id):
    sql = """
    SELECT
        sc.id AS salon_id,
        sc.name AS salon,
        c.nombre AS carrera,
        COUNT(DISTINCT sms.student_id) AS total_alumnos
    FROM study_classrooms sc
    INNER JOIN careers c ON c.id = sc.career_id
    LEFT JOIN study_modules sm ON sm.study_classroom_id = sc.id
    LEFT JOIN study_module_students sms ON sms.study_module_id = sm.id
    WHERE sc.id = %s
    GROUP BY sc.id, sc.name, c.nombre
    """
    return ejecutar_sql(sql, (salon_id,), uno=True)


def profesores_por_salon_id(salon_id):
    sql = """
    SELECT DISTINCT
        sc.id AS salon_id,
        sc.name AS salon,
        c.nombre AS carrera,
        sm.id AS modulo_id,
        sm.name AS modulo,
        p.name AS profesor,
        p.dni,
        u.codigo_usuario,
        smp.status AS estado_asignacion
    FROM study_classrooms sc
    INNER JOIN careers c ON c.id = sc.career_id
    INNER JOIN study_modules sm ON sm.study_classroom_id = sc.id
    INNER JOIN study_module_professors smp ON smp.study_module_id = sm.id
    INNER JOIN users u ON u.id = smp.professor_id
    LEFT JOIN user_profiles p ON p.user_id = u.id
    WHERE sc.id = %s
    ORDER BY sm.name, p.name
    """
    return ejecutar_sql(sql, (salon_id,))


def aprobados_reprobados_por_modulo_id(modulo_id):
    sql = """
    SELECT
        resultado.modulo_id,
        resultado.modulo,
        resultado.salon,
        resultado.carrera,
        COUNT(*) AS total_alumnos_evaluados,
        SUM(CASE WHEN resultado.promedio >= 13 THEN 1 ELSE 0 END) AS aprobados,
        SUM(CASE WHEN resultado.promedio < 13 THEN 1 ELSE 0 END) AS reprobados,
        ROUND(AVG(resultado.promedio), 2) AS promedio_general
    FROM (
        SELECT
            sm.id AS modulo_id,
            sm.name AS modulo,
            sc.name AS salon,
            c.nombre AS carrera,
            sms.student_id,
            ROUND(AVG(g.grade), 2) AS promedio
        FROM study_modules sm
        INNER JOIN study_classrooms sc ON sc.id = sm.study_classroom_id
        INNER JOIN careers c ON c.id = sc.career_id
        INNER JOIN study_module_students sms ON sms.study_module_id = sm.id
        INNER JOIN study_student_grades g
            ON g.study_module_id = sm.id
            AND g.student_id = sms.student_id
            AND g.grade IS NOT NULL
        WHERE sm.id = %s
        GROUP BY
            sm.id,
            sm.name,
            sc.name,
            c.nombre,
            sms.student_id
    ) AS resultado
    GROUP BY
        resultado.modulo_id,
        resultado.modulo,
        resultado.salon,
        resultado.carrera
    """
    return ejecutar_sql(sql, (modulo_id,), uno=True)


def aprobados_reprobados_por_profesor_dni(dni):
    sql = """
    SELECT
        resultado.profesor,
        resultado.dni,
        resultado.modulo_id,
        resultado.modulo,
        resultado.salon,
        resultado.carrera,
        COUNT(*) AS total_alumnos_evaluados,
        SUM(CASE WHEN resultado.promedio >= 13 THEN 1 ELSE 0 END) AS aprobados,
        SUM(CASE WHEN resultado.promedio < 13 THEN 1 ELSE 0 END) AS reprobados,
        ROUND(AVG(resultado.promedio), 2) AS promedio_general
    FROM (
        SELECT
            pp.name AS profesor,
            pp.dni,
            sm.id AS modulo_id,
            sm.name AS modulo,
            sc.name AS salon,
            c.nombre AS carrera,
            sms.student_id,
            ROUND(AVG(g.grade), 2) AS promedio
        FROM study_module_professors smp
        INNER JOIN users up ON up.id = smp.professor_id
        LEFT JOIN user_profiles pp ON pp.user_id = up.id
        INNER JOIN study_modules sm ON sm.id = smp.study_module_id
        INNER JOIN study_classrooms sc ON sc.id = sm.study_classroom_id
        INNER JOIN careers c ON c.id = sc.career_id
        INNER JOIN study_module_students sms ON sms.study_module_id = sm.id
        INNER JOIN study_student_grades g
            ON g.study_module_id = sm.id
            AND g.student_id = sms.student_id
            AND g.grade IS NOT NULL
        WHERE pp.dni = %s
        GROUP BY
            pp.name,
            pp.dni,
            sm.id,
            sm.name,
            sc.name,
            c.nombre,
            sms.student_id
    ) AS resultado
    GROUP BY
        resultado.profesor,
        resultado.dni,
        resultado.modulo_id,
        resultado.modulo,
        resultado.salon,
        resultado.carrera
    ORDER BY resultado.salon, resultado.modulo
    """
    return ejecutar_sql(sql, (dni,))


def detalle_plantilla_estudio_por_salon_id(salon_id):
    sql = """
    SELECT
        sc.id AS salon_id,
        sc.name AS salon,
        sc.status AS estado_salon,
        sc.start_date AS inicio_salon,
        sc.end_date AS fin_salon,
        c.nombre AS carrera,
        at.name AS plantilla_base,

        sm.id AS modulo_id,
        sm.name AS modulo,
        sm.status AS estado_modulo,
        sm.start_date AS inicio_modulo,
        sm.end_date AS fin_modulo,
        sm.start_time AS hora_inicio,
        sm.end_time AS hora_fin,

        profesor_profile.name AS profesor,
        profesor_profile.dni AS dni_profesor,
        profesor_user.codigo_usuario AS codigo_profesor,

        alumno_profile.name AS alumno,
        alumno_profile.dni AS dni_alumno,
        alumno_user.codigo_usuario AS codigo_alumno,
        sms.academic_status AS estado_academico_alumno

    FROM study_classrooms sc
    INNER JOIN careers c ON c.id = sc.career_id
    INNER JOIN academic_templates at ON at.id = sc.academic_template_id

    LEFT JOIN study_modules sm ON sm.study_classroom_id = sc.id

    LEFT JOIN study_module_professors smp ON smp.study_module_id = sm.id
    LEFT JOIN users profesor_user ON profesor_user.id = smp.professor_id
    LEFT JOIN user_profiles profesor_profile ON profesor_profile.user_id = profesor_user.id

    LEFT JOIN study_module_students sms ON sms.study_module_id = sm.id
    LEFT JOIN users alumno_user ON alumno_user.id = sms.student_id
    LEFT JOIN user_profiles alumno_profile ON alumno_profile.user_id = alumno_user.id

    WHERE sc.id = %s

    ORDER BY
        sm.start_date,
        sm.name,
        alumno_profile.name
    """
    return ejecutar_sql(sql, (salon_id,))


def resumen_plantilla_estudio_por_salon_id(salon_id):
    sql = """
    SELECT
        sc.id AS salon_id,
        sc.name AS salon,
        sc.status AS estado_salon,
        sc.start_date,
        sc.end_date,
        c.nombre AS carrera,
        at.name AS plantilla_base,
        COUNT(DISTINCT sm.id) AS total_modulos,
        COUNT(DISTINCT sms.student_id) AS total_alumnos,
        COUNT(DISTINCT smp.professor_id) AS total_profesores
    FROM study_classrooms sc
    INNER JOIN careers c ON c.id = sc.career_id
    INNER JOIN academic_templates at ON at.id = sc.academic_template_id
    LEFT JOIN study_modules sm ON sm.study_classroom_id = sc.id
    LEFT JOIN study_module_students sms ON sms.study_module_id = sm.id
    LEFT JOIN study_module_professors smp ON smp.study_module_id = sm.id
    WHERE sc.id = %s
    GROUP BY
        sc.id,
        sc.name,
        sc.status,
        sc.start_date,
        sc.end_date,
        c.nombre,
        at.name
    """
    return ejecutar_sql(sql, (salon_id,), uno=True)


def modulos_por_salon_id(salon_id):
    sql = """
    SELECT
        sm.id AS modulo_id,
        sm.name AS modulo,
        sm.status AS estado_modulo,
        sm.start_date,
        sm.end_date,
        sm.start_time,
        sm.end_time,
        COUNT(DISTINCT sms.student_id) AS total_alumnos,
        COUNT(DISTINCT smp.professor_id) AS total_profesores
    FROM study_modules sm
    LEFT JOIN study_module_students sms ON sms.study_module_id = sm.id
    LEFT JOIN study_module_professors smp ON smp.study_module_id = sm.id
    WHERE sm.study_classroom_id = %s
    GROUP BY
        sm.id,
        sm.name,
        sm.status,
        sm.start_date,
        sm.end_date,
        sm.start_time,
        sm.end_time
    ORDER BY sm.start_date, sm.name
    """
    return ejecutar_sql(sql, (salon_id,))


def alumnos_por_modulo_id(modulo_id):
    sql = """
    SELECT
        sm.id AS modulo_id,
        sm.name AS modulo,
        sc.name AS salon,
        c.nombre AS carrera,
        p.name AS alumno,
        p.dni,
        u.codigo_usuario,
        sms.academic_status AS estado_academico
    FROM study_module_students sms
    INNER JOIN study_modules sm ON sm.id = sms.study_module_id
    INNER JOIN study_classrooms sc ON sc.id = sm.study_classroom_id
    INNER JOIN careers c ON c.id = sc.career_id
    INNER JOIN users u ON u.id = sms.student_id
    LEFT JOIN user_profiles p ON p.user_id = u.id
    WHERE sm.id = %s
    ORDER BY p.name
    """
    return ejecutar_sql(sql, (modulo_id,))


def detalle_profesores():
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
        p.especialidad,
        COUNT(DISTINCT smp.study_module_id) AS modulos_asignados
    FROM users u
    LEFT JOIN user_profiles p ON p.user_id = u.id
    LEFT JOIN study_module_professors smp ON smp.professor_id = u.id
    WHERE u.role = 'profesor'
    GROUP BY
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
    ORDER BY p.name
    LIMIT 50
    """
    return ejecutar_sql(sql)

def profesores_por_carrera(nombre_carrera):
    sql = """
    SELECT
        u.id,
        u.codigo_usuario,
        u.role,
        u.access_status,
        u.user_status,
        p.name AS profesor,
        p.dni,
        p.personal_email,
        p.phone,
        p.especialidad,
        c.nombre AS carrera,
        COUNT(DISTINCT sm.id) AS modulos_asignados,
        COUNT(DISTINCT sc.id) AS salones_asignados
    FROM users u
    INNER JOIN user_profiles p ON p.user_id = u.id
    INNER JOIN study_module_professors smp ON smp.professor_id = u.id
    INNER JOIN study_modules sm ON sm.id = smp.study_module_id
    INNER JOIN study_classrooms sc ON sc.id = sm.study_classroom_id
    INNER JOIN careers c ON c.id = sc.career_id
    WHERE u.role = 'profesor'
    AND c.nombre LIKE %s
    AND smp.status = 'activo'
    GROUP BY
        u.id,
        u.codigo_usuario,
        u.role,
        u.access_status,
        u.user_status,
        p.name,
        p.dni,
        p.personal_email,
        p.phone,
        p.especialidad,
        c.nombre
    ORDER BY p.name
    LIMIT 50
    """
    return ejecutar_sql(sql, (f"%{nombre_carrera}%",))

def detalle_alumnos():
    sql = """
    SELECT
        u.id,
        u.codigo_usuario,
        u.role,
        u.access_status,
        u.user_status,
        p.name AS alumno,
        p.dni,
        p.personal_email,
        p.phone,
        COUNT(DISTINCT sms.study_module_id) AS modulos_matriculados,
        COUNT(DISTINCT sc.id) AS salones_asociados
    FROM users u
    LEFT JOIN user_profiles p ON p.user_id = u.id
    LEFT JOIN study_module_students sms ON sms.student_id = u.id
    LEFT JOIN study_modules sm ON sm.id = sms.study_module_id
    LEFT JOIN study_classrooms sc ON sc.id = sm.study_classroom_id
    WHERE u.role = 'alumno'
    GROUP BY
        u.id,
        u.codigo_usuario,
        u.role,
        u.access_status,
        u.user_status,
        p.name,
        p.dni,
        p.personal_email,
        p.phone
    ORDER BY p.name
    LIMIT 50
    """
    return ejecutar_sql(sql)


def alumnos_por_carrera(nombre_carrera):
    sql = """
    SELECT
        u.id,
        u.codigo_usuario,
        u.role,
        u.access_status,
        u.user_status,
        p.name AS alumno,
        p.dni,
        p.personal_email,
        p.phone,
        c.nombre AS carrera,
        COUNT(DISTINCT sc.id) AS salones_asociados,
        COUNT(DISTINCT sms.study_module_id) AS modulos_matriculados
    FROM users u
    INNER JOIN user_profiles p ON p.user_id = u.id
    INNER JOIN study_module_students sms ON sms.student_id = u.id
    INNER JOIN study_modules sm ON sm.id = sms.study_module_id
    INNER JOIN study_classrooms sc ON sc.id = sm.study_classroom_id
    INNER JOIN careers c ON c.id = sc.career_id
    WHERE u.role = 'alumno'
    AND c.nombre LIKE %s
    GROUP BY
        u.id,
        u.codigo_usuario,
        u.role,
        u.access_status,
        u.user_status,
        p.name,
        p.dni,
        p.personal_email,
        p.phone,
        c.nombre
    ORDER BY p.name
    LIMIT 50
    """
    return ejecutar_sql(sql, (f"%{nombre_carrera}%",))


def cantidad_alumnos_general():
    sql = """
    SELECT
        COUNT(*) AS total_alumnos
    FROM users
    WHERE role = 'alumno'
    """
    return ejecutar_sql(sql, uno=True)


def cantidad_profesores_general():
    sql = """
    SELECT
        COUNT(*) AS total_profesores
    FROM users
    WHERE role = 'profesor'
    """
    return ejecutar_sql(sql, uno=True)


# ==========================================================
# CONSULTAS FINANCIERAS REALES
# Tablas correctas:
# - study_module_finances
# - study_module_payments
# ==========================================================

def alumnos_con_deuda():
    sql = """
    SELECT
        p.name AS alumno,
        p.dni,
        u.codigo_usuario,
        c.nombre AS carrera,
        sc.name AS salon,
        sm.name AS modulo,
        SUM(smf.final_amount) AS monto_total,
        SUM(smf.paid_amount) AS monto_pagado,
        SUM(smf.debt_amount) AS deuda_pendiente,
        smf.financial_status AS estado_financiero
    FROM study_module_finances smf
    INNER JOIN users u ON u.id = smf.student_id
    LEFT JOIN user_profiles p ON p.user_id = u.id
    INNER JOIN study_modules sm ON sm.id = smf.study_module_id
    INNER JOIN study_classrooms sc ON sc.id = sm.study_classroom_id
    INNER JOIN careers c ON c.id = sc.career_id
    WHERE smf.debt_amount > 0
    GROUP BY
        p.name,
        p.dni,
        u.codigo_usuario,
        c.nombre,
        sc.name,
        sm.name,
        smf.financial_status
    ORDER BY deuda_pendiente DESC
    LIMIT 50
    """
    return ejecutar_sql(sql)


def buscar_alumnos_financiero_por_nombre(nombre):
    sql = """
    SELECT DISTINCT
        u.id,
        p.name AS alumno,
        p.dni,
        u.codigo_usuario,
        u.role,
        u.user_status,
        u.access_status
    FROM users u
    INNER JOIN user_profiles p ON p.user_id = u.id
    INNER JOIN study_module_finances smf ON smf.student_id = u.id
    WHERE u.role = 'alumno'
    AND p.name LIKE %s
    ORDER BY p.name
    LIMIT 10
    """
    return ejecutar_sql(sql, (f"%{nombre}%",))


def deuda_alumno_por_dni(dni):
    sql = """
    SELECT
        p.name AS alumno,
        p.dni,
        u.codigo_usuario,
        c.nombre AS carrera,
        sc.name AS salon,
        sm.name AS modulo,
        SUM(smf.final_amount) AS monto_total,
        SUM(smf.paid_amount) AS monto_pagado,
        SUM(smf.debt_amount) AS deuda_pendiente,
        smf.financial_status AS estado_financiero
    FROM study_module_finances smf
    INNER JOIN users u ON u.id = smf.student_id
    LEFT JOIN user_profiles p ON p.user_id = u.id
    INNER JOIN study_modules sm ON sm.id = smf.study_module_id
    INNER JOIN study_classrooms sc ON sc.id = sm.study_classroom_id
    INNER JOIN careers c ON c.id = sc.career_id
    WHERE p.dni = %s
    GROUP BY
        p.name,
        p.dni,
        u.codigo_usuario,
        c.nombre,
        sc.name,
        sm.name,
        smf.financial_status
    ORDER BY c.nombre, sc.name, sm.name
    """
    return ejecutar_sql(sql, (dni,))


def pagos_alumno_por_dni(dni):
    sql = """
    SELECT
        p.name AS alumno,
        p.dni,
        u.codigo_usuario,
        c.nombre AS carrera,
        sc.name AS salon,
        sm.name AS modulo,
        smf.base_amount AS monto_base,
        smf.discount_amount AS descuento,
        smf.extra_amount AS monto_extra,
        smf.scholarship_amount AS beca,
        smf.final_amount AS monto_total,
        smf.paid_amount AS monto_pagado,
        smf.debt_amount AS deuda_pendiente,
        smf.financial_status AS estado_financiero,
        smf.agreement_name AS convenio,
        smf.agreement_description AS detalle_convenio,
        smf.observation AS observacion_financiera
    FROM study_module_finances smf
    INNER JOIN users u ON u.id = smf.student_id
    LEFT JOIN user_profiles p ON p.user_id = u.id
    INNER JOIN study_modules sm ON sm.id = smf.study_module_id
    INNER JOIN study_classrooms sc ON sc.id = sm.study_classroom_id
    INNER JOIN careers c ON c.id = sc.career_id
    WHERE p.dni = %s
    ORDER BY c.nombre, sc.name, sm.name
    """
    return ejecutar_sql(sql, (dni,))


def cronograma_pagos_alumno_por_dni(dni):
    sql = """
    SELECT
        p.name AS alumno,
        p.dni,
        c.nombre AS carrera,
        sc.name AS salon,
        sm.name AS modulo,
        smp.amount AS monto,
        smp.payment_date AS fecha_programada,
        smp.payment_method AS metodo_pago,
        smp.operation_code AS codigo_operacion,
        smp.voucher_number AS numero_comprobante,
        smp.status AS estado_registro,
        smp.payment_status AS estado_pago,
        smp.paid_at AS fecha_pagado,
        smp.observation AS observacion
    FROM study_module_payments smp
    INNER JOIN users u ON u.id = smp.student_id
    LEFT JOIN user_profiles p ON p.user_id = u.id
    INNER JOIN study_modules sm ON sm.id = smp.study_module_id
    INNER JOIN study_classrooms sc ON sc.id = sm.study_classroom_id
    INNER JOIN careers c ON c.id = sc.career_id
    WHERE p.dni = %s
    ORDER BY c.nombre, sc.name, sm.name, smp.payment_date
    """
    return ejecutar_sql(sql, (dni,))


def deudas_por_carrera(nombre_carrera):
    sql = """
    SELECT
        c.nombre AS carrera,
        p.name AS alumno,
        p.dni,
        u.codigo_usuario,
        sc.name AS salon,
        sm.name AS modulo,
        SUM(smf.final_amount) AS monto_total,
        SUM(smf.paid_amount) AS monto_pagado,
        SUM(smf.debt_amount) AS deuda_pendiente,
        smf.financial_status AS estado_financiero
    FROM study_module_finances smf
    INNER JOIN users u ON u.id = smf.student_id
    LEFT JOIN user_profiles p ON p.user_id = u.id
    INNER JOIN study_modules sm ON sm.id = smf.study_module_id
    INNER JOIN study_classrooms sc ON sc.id = sm.study_classroom_id
    INNER JOIN careers c ON c.id = sc.career_id
    WHERE smf.debt_amount > 0
    AND c.nombre LIKE %s
    GROUP BY
        c.nombre,
        p.name,
        p.dni,
        u.codigo_usuario,
        sc.name,
        sm.name,
        smf.financial_status
    ORDER BY deuda_pendiente DESC
    LIMIT 50
    """
    return ejecutar_sql(sql, (f"%{nombre_carrera}%",))


def deudas_por_modulo_id(modulo_id):
    sql = """
    SELECT
        c.nombre AS carrera,
        sc.name AS salon,
        sm.name AS modulo,
        p.name AS alumno,
        p.dni,
        u.codigo_usuario,
        SUM(smf.final_amount) AS monto_total,
        SUM(smf.paid_amount) AS monto_pagado,
        SUM(smf.debt_amount) AS deuda_pendiente,
        smf.financial_status AS estado_financiero
    FROM study_module_finances smf
    INNER JOIN users u ON u.id = smf.student_id
    LEFT JOIN user_profiles p ON p.user_id = u.id
    INNER JOIN study_modules sm ON sm.id = smf.study_module_id
    INNER JOIN study_classrooms sc ON sc.id = sm.study_classroom_id
    INNER JOIN careers c ON c.id = sc.career_id
    WHERE smf.debt_amount > 0
    AND sm.id = %s
    GROUP BY
        c.nombre,
        sc.name,
        sm.name,
        p.name,
        p.dni,
        u.codigo_usuario,
        smf.financial_status
    ORDER BY deuda_pendiente DESC
    LIMIT 50
    """
    return ejecutar_sql(sql, (modulo_id,))


def resumen_pagos_general():
    sql = """
    SELECT
        COUNT(DISTINCT smf.student_id) AS total_alumnos_con_finanzas,
        COUNT(DISTINCT CASE WHEN smf.debt_amount > 0 THEN smf.student_id END) AS alumnos_con_deuda,
        SUM(smf.final_amount) AS monto_total,
        SUM(smf.paid_amount) AS monto_pagado,
        SUM(smf.debt_amount) AS deuda_total
    FROM study_module_finances smf
    """
    return ejecutar_sql(sql, uno=True)