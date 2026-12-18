
from base_datos.conexion import conectar


def probar_conexion():
    conexion = conectar()

    if conexion is None:
        print("No se pudo conectar a MySQL.")
        return

    try:
        cursor = conexion.cursor()

        cursor.execute("SELECT DATABASE()")
        resultado = cursor.fetchone()

        print("¡Conexión exitosa!")
        print("Base de datos:", resultado[0])

        cursor.execute("SHOW TABLES")

        print("\nTablas disponibles:")

        for tabla in cursor.fetchall():
            print("-", tabla[0])

        cursor.close()

    except Exception as error:
        print("Error:", error)

    finally:
        conexion.close()


if __name__ == "__main__":
    probar_conexion()
