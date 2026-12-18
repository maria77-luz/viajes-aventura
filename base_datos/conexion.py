import mysql.connector

CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "",
    "database": "viajes_aventura",
}


def conectar():
    try:
        return mysql.connector.connect(**CONFIG)
    except mysql.connector.Error as error:
        print("Error de conexion:", error)
        return None