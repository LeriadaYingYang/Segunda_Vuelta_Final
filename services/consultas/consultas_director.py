from services.consultas.conexion_consultas import ejecutar_sql


def buscar_director_por_id(user_id):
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
        p.phone
    FROM users u
    LEFT JOIN user_profiles p ON p.user_id = u.id
    WHERE u.id = %s
    AND u.role = 'director'
    LIMIT 1
    """

    return ejecutar_sql(sql, (user_id,), uno=True)