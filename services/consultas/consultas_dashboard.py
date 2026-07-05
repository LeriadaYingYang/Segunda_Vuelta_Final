from services.consultas.conexion_consultas import ejecutar_sql


def resumen_director():
    sql = """
    SELECT
        (SELECT COUNT(*) FROM users WHERE role = 'alumno') AS alumnos,
        (SELECT COUNT(*) FROM users WHERE role = 'profesor') AS profesores,
        (SELECT COUNT(*) FROM users WHERE role = 'secretaria') AS secretarias,
        (SELECT COUNT(*) FROM careers WHERE estado = 'Activa') AS carreras_activas,
        (SELECT COUNT(*) FROM academic_templates) AS plantillas_base,
        (SELECT COUNT(*) FROM study_classrooms) AS salones,
        (SELECT COUNT(*) FROM study_modules) AS modulos,
        (SELECT COUNT(*) FROM study_module_students) AS matriculas,
        (SELECT COUNT(*) FROM study_student_grades) AS notas,
        (SELECT COUNT(*) FROM study_attendance_sessions WHERE status = 'listo') AS asistencias_listas,
        (SELECT COALESCE(SUM(debt_amount), 0) FROM study_module_finances) AS deuda_total,
        (SELECT COALESCE(SUM(paid_amount), 0) FROM study_module_finances) AS pagado_total
    """
    return ejecutar_sql(sql, uno=True)