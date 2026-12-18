import mysql.connector

TABLAS = {
    "usuarios": """
        CREATE TABLE IF NOT EXISTS usuarios (
            id INT AUTO_INCREMENT PRIMARY KEY,
            nombre VARCHAR(60) NOT NULL,
            correo VARCHAR(100) NOT NULL UNIQUE,
            salt VARBINARY(16) NOT NULL,
            password_hash VARBINARY(32) NOT NULL,
            rol VARCHAR(15) NOT NULL,
            telefono VARCHAR(20),
            cargo VARCHAR(50)
        )
    """,
    "destinos": """
        CREATE TABLE IF NOT EXISTS destinos (
            id INT AUTO_INCREMENT PRIMARY KEY,
            nombre VARCHAR(60) NOT NULL,
            pais VARCHAR(50) NOT NULL,
            descripcion VARCHAR(200),
            costo DECIMAL(10,2) NOT NULL
        )
    """,
    "paquetes": """
        CREATE TABLE IF NOT EXISTS paquetes (
            id INT AUTO_INCREMENT PRIMARY KEY,
            nombre VARCHAR(80) NOT NULL,
            fecha_inicio DATE NOT NULL,
            fecha_fin DATE NOT NULL,
            cupos INT NOT NULL,
            precio_base DECIMAL(10,2) NOT NULL
        )
    """,
    "paquete_destino": """
        CREATE TABLE IF NOT EXISTS paquete_destino (
            paquete_id INT NOT NULL,
            destino_id INT NOT NULL,
            PRIMARY KEY (paquete_id, destino_id),
            FOREIGN KEY (paquete_id) REFERENCES paquetes(id),
            FOREIGN KEY (destino_id) REFERENCES destinos(id)
        )
    """,
    "reservas": """
        CREATE TABLE IF NOT EXISTS reservas (
            id INT AUTO_INCREMENT PRIMARY KEY,
            usuario_id INT NOT NULL,
            paquete_id INT NOT NULL,
            cantidad_personas INT NOT NULL,
            total DECIMAL(12,2) NOT NULL,
            estado VARCHAR(15) NOT NULL DEFAULT 'confirmada',
            fecha_reserva DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (usuario_id) REFERENCES usuarios(id),
            FOREIGN KEY (paquete_id) REFERENCES paquetes(id)
        )
    """,
}


def crear_base():
    conexion = None
    try:
        # Primero se conecta al servidor, sin elegir base de datos
        conexion = mysql.connector.connect(host="localhost", user="root",
                                           password="")
        cursor = conexion.cursor()
        cursor.execute("CREATE DATABASE IF NOT EXISTS viajes_aventura "
                       "CHARACTER SET utf8mb4")
        cursor.execute("USE viajes_aventura")
        print("Base de datos viajes_aventura lista.")

        for nombre, sql in TABLAS.items():
            cursor.execute(sql)
            print(f"Tabla {nombre} lista.")

        conexion.commit()
    except mysql.connector.Error as error:
        print("Error:", error)
    finally:
        if conexion is not None and conexion.is_connected():
            conexion.close()


if __name__ == "__main__":
    crear_base()