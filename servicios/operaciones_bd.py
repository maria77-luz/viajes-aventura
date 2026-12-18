
from base_datos.conexion import conectar


class OperacionesBD:

    # ==========================================
    # DESTINOS
    # ==========================================

    @staticmethod
    def registrarDestino(destino):
        conexion = conectar()

        if conexion is None:
            return False

        cursor = None

        try:
            cursor = conexion.cursor()

            sql = """
                INSERT INTO destinos (nombre, pais, descripcion, costo)
                VALUES (%s, %s, %s, %s)
            """

            valores = (
                destino.nombre,
                destino.pais,
                destino.descripcion,
                destino.costo
            )

            cursor.execute(sql, valores)
            conexion.commit()

            print("Destino registrado correctamente.")
            return True

        except Exception as error:
            conexion.rollback()
            print("Error al registrar destino:", error)
            return False

        finally:
            if cursor:
                cursor.close()
            conexion.close()

    @staticmethod
    def listarDestinos():
        conexion = conectar()

        if conexion is None:
            return []

        cursor = None

        try:
            cursor = conexion.cursor(dictionary=True)
            cursor.execute("SELECT * FROM destinos ORDER BY id")
            return cursor.fetchall()

        except Exception as error:
            print("Error al listar destinos:", error)
            return []

        finally:
            if cursor:
                cursor.close()
            conexion.close()

    @staticmethod
    def modificarDestino(id, nombre, pais, descripcion, costo):
        conexion = conectar()

        if conexion is None:
            return False

        cursor = None

        try:
            cursor = conexion.cursor()

            sql = """
                UPDATE destinos
                SET nombre = %s, pais = %s,
                    descripcion = %s, costo = %s
                WHERE id = %s
            """

            cursor.execute(
                sql, (nombre, pais, descripcion, costo, id)
            )
            conexion.commit()

            return cursor.rowcount > 0

        except Exception as error:
            conexion.rollback()
            print("Error al modificar destino:", error)
            return False

        finally:
            if cursor:
                cursor.close()
            conexion.close()

    @staticmethod
    def eliminarDestino(id):
        conexion = conectar()

        if conexion is None:
            return False

        cursor = None

        try:
            cursor = conexion.cursor()

            cursor.execute(
                "DELETE FROM destinos WHERE id = %s", (id,)
            )

            conexion.commit()
            return cursor.rowcount > 0

        except Exception as error:
            conexion.rollback()
            print("Error al eliminar destino:", error)
            return False

        finally:
            if cursor:
                cursor.close()
            conexion.close()

    # ==========================================
    # PAQUETES TURISTICOS
    # ==========================================

    @staticmethod
    def registrarPaquete(nombre, fecha_inicio, fecha_fin,
                         cupos, precio_base, destinos_ids):
        conexion = conectar()

        if conexion is None:
            return False

        cursor = None

        try:
            cursor = conexion.cursor()

            sql = """
                INSERT INTO paquetes
                (nombre, fecha_inicio, fecha_fin, cupos, precio_base)
                VALUES (%s, %s, %s, %s, %s)
            """

            cursor.execute(
                sql,
                (nombre, fecha_inicio, fecha_fin, cupos, precio_base)
            )

            paquete_id = cursor.lastrowid

            for destino_id in destinos_ids:
                cursor.execute(
                    """
                    INSERT INTO paquete_destino
                    (paquete_id, destino_id)
                    VALUES (%s, %s)
                    """,
                    (paquete_id, destino_id)
                )

            conexion.commit()
            print("Paquete registrado correctamente.")
            return paquete_id

        except Exception as error:
            conexion.rollback()
            print("Error al registrar paquete:", error)
            return False

        finally:
            if cursor:
                cursor.close()
            conexion.close()

    @staticmethod
    def listarPaquetes():
        conexion = conectar()

        if conexion is None:
            return []

        cursor = None

        try:
            cursor = conexion.cursor(dictionary=True)

            sql = """
                SELECT
                    p.id,
                    p.nombre,
                    p.fecha_inicio,
                    p.fecha_fin,
                    p.cupos,
                    p.precio_base,
                    GROUP_CONCAT(d.nombre SEPARATOR ', ') AS destinos
                FROM paquetes p
                LEFT JOIN paquete_destino pd
                    ON p.id = pd.paquete_id
                LEFT JOIN destinos d
                    ON pd.destino_id = d.id
                GROUP BY
                    p.id, p.nombre, p.fecha_inicio,
                    p.fecha_fin, p.cupos, p.precio_base
                ORDER BY p.id
            """

            cursor.execute(sql)
            return cursor.fetchall()

        except Exception as error:
            print("Error al listar paquetes:", error)
            return []

        finally:
            if cursor:
                cursor.close()
            conexion.close()

    @staticmethod
    def modificarPaquete(id, nombre, fecha_inicio, fecha_fin,
                         cupos, precio_base):
        conexion = conectar()

        if conexion is None:
            return False

        cursor = None

        try:
            cursor = conexion.cursor()

            sql = """
                UPDATE paquetes
                SET nombre = %s,
                    fecha_inicio = %s,
                    fecha_fin = %s,
                    cupos = %s,
                    precio_base = %s
                WHERE id = %s
            """

            cursor.execute(
                sql,
                (nombre, fecha_inicio, fecha_fin,
                 cupos, precio_base, id)
            )

            conexion.commit()
            return cursor.rowcount > 0

        except Exception as error:
            conexion.rollback()
            print("Error al modificar paquete:", error)
            return False

        finally:
            if cursor:
                cursor.close()
            conexion.close()

    @staticmethod
    def eliminarPaquete(id):
        conexion = conectar()

        if conexion is None:
            return False

        cursor = None

        try:
            cursor = conexion.cursor()

            cursor.execute(
                "DELETE FROM paquetes WHERE id = %s", (id,)
            )

            conexion.commit()
            return cursor.rowcount > 0

        except Exception as error:
            conexion.rollback()
            print("Error al eliminar paquete:", error)
            return False

        finally:
            if cursor:
                cursor.close()
            conexion.close()

    # ==========================================
    # RESERVAS
    # ==========================================

    @staticmethod
    def registrarReserva(usuario_id, paquete_id,
                         cantidad_personas, total):

        conexion = conectar()

        if conexion is None:
            return False

        cursor = None

        try:
            cursor = conexion.cursor()

            conexion.start_transaction()

            # Bloquear el paquete mientras se verifica su disponibilidad.
            cursor.execute(
                """
                SELECT cupos
                FROM paquetes
                WHERE id = %s
                FOR UPDATE
                """,
                (paquete_id,)
            )

            paquete = cursor.fetchone()

            if paquete is None:
                raise ValueError("El paquete no existe.")

            if cantidad_personas <= 0:
                raise ValueError("La cantidad debe ser mayor a cero.")

            if paquete[0] < cantidad_personas:
                raise ValueError("No hay suficientes cupos disponibles.")

            cursor.execute(
                """
                INSERT INTO reservas
                (usuario_id, paquete_id, cantidad_personas, total)
                VALUES (%s, %s, %s, %s)
                """,
                (usuario_id, paquete_id, cantidad_personas, total)
            )

            cursor.execute(
                """
                UPDATE paquetes
                SET cupos = cupos - %s
                WHERE id = %s
                """,
                (cantidad_personas, paquete_id)
            )

            conexion.commit()
            print("Reserva registrada correctamente.")
            return cursor.lastrowid

        except Exception as error:
            conexion.rollback()
            print("Error al registrar reserva:", error)
            return False

        finally:
            if cursor:
                cursor.close()
            conexion.close()

    @staticmethod
    def consultarHistorial(usuario_id):
        conexion = conectar()

        if conexion is None:
            return []

        cursor = None

        try:
            cursor = conexion.cursor(dictionary=True)

            sql = """
                SELECT
                    r.id,
                    r.usuario_id,
                    r.paquete_id,
                    r.cantidad_personas,
                    r.total,
                    r.estado,
                    r.fecha_reserva,
                    p.nombre AS nombre_paquete
                FROM reservas r
                INNER JOIN paquetes p
                    ON r.paquete_id = p.id
                WHERE r.usuario_id = %s
                ORDER BY r.fecha_reserva DESC
            """

            cursor.execute(sql, (usuario_id,))
            return cursor.fetchall()

        except Exception as error:
            print("Error al consultar historial:", error)
            return []

        finally:
            if cursor:
                cursor.close()
            conexion.close()
