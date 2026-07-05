from services.consultas.conexion_consultas import ejecutar_sql


def listar_plantillas():
    sql = """
    SELECT
        at.id,
        at.name,
        at.status,
        c.nombre AS carrera,
        COUNT(DISTINCT am.id) AS modulos,
        COUNT(DISTINCT au.id) AS unidades
    FROM academic_templates at
    LEFT JOIN careers c ON c.id = at.career_id
    LEFT JOIN academic_modules am ON am.academic_template_id = at.id
    LEFT JOIN academic_units au ON au.academic_module_id = am.id
    GROUP BY at.id, at.name, at.status, c.nombre
    ORDER BY at.id DESC
    LIMIT 10
    """
    return ejecutar_sql(sql)