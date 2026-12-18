
from base_datos.conexion import conectar


class OperacionesBD:
    """Gestiona las operaciones CRUD de Viajes Aventura."""

    # ---------------- DESTINOS ----------------

    def registrarDestino(self, destino):
        conexion = conectar()

        if conexion is None:
            return False

        cursor = None

        try:
            cursor = conexion.cursor()

            sql = """
                INSERT INTO destinos
                (nombre, pais, descripcion, costo)
                VALUES (%s, %s, %s, %s)
            """

            cursor.execute(sql, (
                destino.nombre,
                destino.pais,
                destino.descripcion,
                destino.costo
            ))

            conexion.commit()
            return cursor.lastrowid

        except Exception as error:
            conexion.rollback()
            print("Error al registrar destino:", error)
            return False

        finally:
            if cursor:
                cursor.close()
            conexion.close()

    def listarDestinos(self):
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

    def modificarDestino(self, id, nombre, pais, descripcion, costo):
        conexion = conectar()

        if conexion is None:
            return False

        cursor = None

        try:
            cursor = conexion.cursor()

            sql = """
                UPDATE destinos
                SET nombre=%s, pais=%s,
                    descripcion=%s, costo=%s
                WHERE id=%s
            """

            cursor.execute(sql, (
                nombre, pais, descripcion, costo, id
            ))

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

    def eliminarDestino(self, id):
        conexion = conectar()

        if conexion is None:
            return False

        cursor = None

        try:
            cursor = conexion.cursor()

            cursor.execute(
                "DELETE FROM paquete_destino WHERE destino_id=%s",
                (id,)
            )

            cursor.execute(
                "DELETE FROM destinos WHERE id=%s",
                (id,)
            )

            eliminado = cursor.rowcount > 0
            conexion.commit()
            return eliminado

        except Exception as error:
            conexion.rollback()
            print("Error al eliminar destino:", error)
            return False

        finally:
            if cursor:
                cursor.close()
            conexion.close()

    # ---------------- PAQUETES ----------------

    def registrarPaquete(self, paquete, destinos_ids):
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

            cursor.execute(sql, (
                paquete.nombre,
                paquete.fechaInicio,
                paquete.fechaFin,
                paquete.cupos,
                paquete.precioBase
            ))

            paquete_id = cursor.lastrowid

            for destino_id in destinos_ids:
                cursor.execute("""
                    INSERT INTO paquete_destino
                    (paquete_id, destino_id)
                    VALUES (%s, %s)
                """, (paquete_id, destino_id))

            conexion.commit()
            return paquete_id

        except Exception as error:
            conexion.rollback()
            print("Error al registrar paquete:", error)
            return False

        finally:
            if cursor:
                cursor.close()
            conexion.close()

    def listarPaquetes(self):
        conexion = conectar()

        if conexion is None:
            return []

        cursor = None

        try:
            cursor = conexion.cursor(dictionary=True)

            cursor.execute("""
                SELECT p.*,
                       GROUP_CONCAT(d.nombre SEPARATOR ', ') AS destinos
                FROM paquetes p
                LEFT JOIN paquete_destino pd
                    ON p.id = pd.paquete_id
                LEFT JOIN destinos d
                    ON pd.destino_id = d.id
                GROUP BY p.id
                ORDER BY p.id
            """)

            return cursor.fetchall()

        except Exception as error:
            print("Error al listar paquetes:", error)
            return []

        finally:
            if cursor:
                cursor.close()
            conexion.close()

    # ---------------- RESERVAS ----------------

    def registrarReserva(self, usuario_id, paquete_id,
                         cantidad_personas, total):

        conexion = conectar()

        if conexion is None:
            return False

        cursor = None

        try:
            cursor = conexion.cursor(dictionary=True)

            conexion.start_transaction()

            cursor.execute("""
                SELECT cupos
                FROM paquetes
                WHERE id=%s
                FOR UPDATE
            """, (paquete_id,))

            paquete = cursor.fetchone()

            if paquete is None:
                raise ValueError("El paquete no existe.")

            cursor.execute("""
                SELECT COALESCE(SUM(cantidad_personas), 0) AS ocupados
                FROM reservas
                WHERE paquete_id=%s
                  AND estado='confirmada'
            """, (paquete_id,))

            ocupados = cursor.fetchone()["ocupados"]

            disponibles = paquete["cupos"] - ocupados

            if cantidad_personas <= 0 or cantidad_personas > disponibles:
                raise ValueError("No hay suficientes cupos disponibles.")

            cursor.execute("""
                INSERT INTO reservas
                (usuario_id, paquete_id, cantidad_personas, total, estado)
                VALUES (%s, %s, %s, %s, 'confirmada')
            """, (
                usuario_id,
                paquete_id,
                cantidad_personas,
                total
            ))

            reserva_id = cursor.lastrowid

            conexion.commit()
            return reserva_id

        except Exception as error:
            conexion.rollback()
            print("Error al registrar reserva:", error)
            return False

        finally:
            if cursor:
                cursor.close()
            conexion.close()

    def consultarHistorial(self, usuario_id):
        conexion = conectar()

        if conexion is None:
            return []

        cursor = None

        try:
            cursor = conexion.cursor(dictionary=True)

            cursor.execute("""
                SELECT r.*, p.nombre AS paquete
                FROM reservas r
                INNER JOIN paquetes p
                    ON r.paquete_id = p.id
                WHERE r.usuario_id = %s
                ORDER BY r.fecha_reserva DESC
            """, (usuario_id,))

            return cursor.fetchall()

        except Exception as error:
            print("Error al consultar historial:", error)
            return []

        finally:
            if cursor:
                cursor.close()
            conexion.close()
