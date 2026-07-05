from database.conexion import obtener_conexion


def ejecutar_sql(sql, params=None, uno=False):
    conexion = obtener_conexion()
    cursor = conexion.cursor(dictionary=True)

    cursor.execute(sql, params or ())
    resultado = cursor.fetchone() if uno else cursor.fetchall()

    cursor.close()
    conexion.close()

    return resultado