from services.consultas.conexion_consultas import ejecutar_sql


def resumen_pagos():
    sql = """
    SELECT
        c.nombre AS carrera,
        COUNT(DISTINCT sc.id) AS salones,
        COUNT(DISTINCT sm.id) AS modulos,
        COUNT(DISTINCT f.student_id) AS alumnos,
        COALESCE(SUM(f.final_amount), 0) AS total_monto,
        COALESCE(SUM(f.paid_amount), 0) AS total_pagado,
        COALESCE(SUM(f.debt_amount), 0) AS total_deuda
    FROM careers c
    LEFT JOIN study_classrooms sc ON sc.career_id = c.id
    LEFT JOIN study_modules sm ON sm.study_classroom_id = sc.id
    LEFT JOIN study_module_finances f ON f.study_module_id = sm.id
    GROUP BY c.nombre
    ORDER BY c.nombre
    """
    return ejecutar_sql(sql)


def pagos_por_dni(dni):
    sql = """
    SELECT
        f.id AS finance_id,
        p.name AS alumno,
        p.dni,
        u.codigo_usuario,
        c.nombre AS carrera,
        sc.name AS salon,
        sm.name AS modulo,

        COALESCE(SUM(
            CASE 
                WHEN pay.status = 'registrado'
                AND LOWER(pay.observation) LIKE 'cuota%'
                THEN pay.amount
                ELSE 0
            END
        ), 0) AS total_base,

        COALESCE(SUM(
            CASE 
                WHEN pay.status = 'registrado'
                AND (
                    pay.observation IS NULL
                    OR LOWER(pay.observation) NOT LIKE 'cuota%'
                )
                THEN pay.amount
                ELSE 0
            END
        ), 0) AS total_extra,

        f.discount_amount AS descuento_por_cuota,

        COALESCE(SUM(
            CASE 
                WHEN pay.status = 'registrado'
                AND LOWER(pay.observation) LIKE 'cuota%'
                THEN LEAST(f.discount_amount, pay.amount)
                ELSE 0
            END
        ), 0) AS descuento_total,

        COALESCE(SUM(
            CASE 
                WHEN pay.status = 'registrado'
                AND LOWER(pay.observation) LIKE 'cuota%'
                THEN GREATEST(pay.amount - LEAST(f.discount_amount, pay.amount), 0)

                WHEN pay.status = 'registrado'
                AND (
                    pay.observation IS NULL
                    OR LOWER(pay.observation) NOT LIKE 'cuota%'
                )
                THEN pay.amount

                ELSE 0
            END
        ), 0) AS monto_final_calculado,

        COALESCE(SUM(
            CASE 
                WHEN pay.status = 'registrado'
                AND pay.payment_status = 'pagado'
                AND LOWER(pay.observation) LIKE 'cuota%'
                THEN GREATEST(pay.amount - LEAST(f.discount_amount, pay.amount), 0)

                WHEN pay.status = 'registrado'
                AND pay.payment_status = 'pagado'
                AND (
                    pay.observation IS NULL
                    OR LOWER(pay.observation) NOT LIKE 'cuota%'
                )
                THEN pay.amount

                ELSE 0
            END
        ), 0) AS pagado_calculado,

        GREATEST(
            COALESCE(SUM(
                CASE 
                    WHEN pay.status = 'registrado'
                    AND LOWER(pay.observation) LIKE 'cuota%'
                    THEN GREATEST(pay.amount - LEAST(f.discount_amount, pay.amount), 0)

                    WHEN pay.status = 'registrado'
                    AND (
                        pay.observation IS NULL
                        OR LOWER(pay.observation) NOT LIKE 'cuota%'
                    )
                    THEN pay.amount

                    ELSE 0
                END
            ), 0)
            -
            COALESCE(SUM(
                CASE 
                    WHEN pay.status = 'registrado'
                    AND pay.payment_status = 'pagado'
                    AND LOWER(pay.observation) LIKE 'cuota%'
                    THEN GREATEST(pay.amount - LEAST(f.discount_amount, pay.amount), 0)

                    WHEN pay.status = 'registrado'
                    AND pay.payment_status = 'pagado'
                    AND (
                        pay.observation IS NULL
                        OR LOWER(pay.observation) NOT LIKE 'cuota%'
                    )
                    THEN pay.amount

                    ELSE 0
                END
            ), 0),
            0
        ) AS deuda_calculada,

        CASE
            WHEN GREATEST(
                COALESCE(SUM(
                    CASE 
                        WHEN pay.status = 'registrado'
                        AND LOWER(pay.observation) LIKE 'cuota%'
                        THEN GREATEST(pay.amount - LEAST(f.discount_amount, pay.amount), 0)

                        WHEN pay.status = 'registrado'
                        AND (
                            pay.observation IS NULL
                            OR LOWER(pay.observation) NOT LIKE 'cuota%'
                        )
                        THEN pay.amount

                        ELSE 0
                    END
                ), 0)
                -
                COALESCE(SUM(
                    CASE 
                        WHEN pay.status = 'registrado'
                        AND pay.payment_status = 'pagado'
                        AND LOWER(pay.observation) LIKE 'cuota%'
                        THEN GREATEST(pay.amount - LEAST(f.discount_amount, pay.amount), 0)

                        WHEN pay.status = 'registrado'
                        AND pay.payment_status = 'pagado'
                        AND (
                            pay.observation IS NULL
                            OR LOWER(pay.observation) NOT LIKE 'cuota%'
                        )
                        THEN pay.amount

                        ELSE 0
                    END
                ), 0),
                0
            ) <= 0 THEN 'pagado'

            WHEN COALESCE(SUM(
                CASE 
                    WHEN pay.status = 'registrado'
                    AND pay.payment_status = 'pagado'
                    THEN 1
                    ELSE 0
                END
            ), 0) > 0 THEN 'parcial'

            ELSE 'pendiente'
        END AS estado_financiero_calculado

    FROM study_module_finances f
    INNER JOIN users u ON u.id = f.student_id
    LEFT JOIN user_profiles p ON p.user_id = u.id
    INNER JOIN study_modules sm ON sm.id = f.study_module_id
    INNER JOIN study_classrooms sc ON sc.id = sm.study_classroom_id
    INNER JOIN careers c ON c.id = sc.career_id
    LEFT JOIN study_module_payments pay ON pay.study_module_finance_id = f.id
    WHERE p.dni = %s
    GROUP BY
        f.id,
        p.name,
        p.dni,
        u.codigo_usuario,
        c.nombre,
        sc.name,
        sm.name,
        f.discount_amount
    ORDER BY c.nombre, sc.name, sm.name
    """
    return ejecutar_sql(sql, (dni,))


def detalle_pagos_por_finanza(finance_id):
    sql = """
    SELECT
        pay.id,
        pay.observation AS concepto,
        pay.amount AS monto_original,
        pay.payment_date,
        pay.payment_method,
        pay.payment_status,
        pay.paid_at,

        CASE 
            WHEN LOWER(pay.observation) LIKE 'cuota%'
            THEN LEAST(f.discount_amount, pay.amount)
            ELSE 0
        END AS descuento_aplicado,

        CASE 
            WHEN LOWER(pay.observation) LIKE 'cuota%'
            THEN GREATEST(pay.amount - LEAST(f.discount_amount, pay.amount), 0)
            ELSE pay.amount
        END AS monto_final,

        CASE
            WHEN LOWER(pay.observation) LIKE 'cuota%' THEN 'cuota'
            ELSE 'extra'
        END AS tipo_pago

    FROM study_module_payments pay
    INNER JOIN study_module_finances f ON f.id = pay.study_module_finance_id
    WHERE pay.study_module_finance_id = %s
    AND pay.status = 'registrado'
    ORDER BY pay.payment_date IS NULL ASC, pay.payment_date ASC, pay.id ASC
    """
    return ejecutar_sql(sql, (finance_id,))