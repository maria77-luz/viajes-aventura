
import hashlib
import hmac
import secrets
import re
from datetime import datetime

from base_datos.conexion import conectar
from servicios.operaciones_bd import OperacionesBD
from modelos.destino import Destino


ITERACIONES = 600_000


# ==========================================
# FUNCIONES GENERALES
# ==========================================

def leer_entero(mensaje, minimo=None):
    while True:
        try:
            valor = int(input(mensaje))
            if minimo is not None and valor < minimo:
                print(f"Debe ingresar un número igual o mayor a {minimo}.")
                continue
            return valor
        except ValueError:
            print("Ingrese un número entero válido.")


def leer_decimal(mensaje, minimo=0):
    while True:
        try:
            valor = float(input(mensaje))
            if valor < minimo:
                print(f"El valor debe ser igual o mayor a {minimo}.")
                continue
            return valor
        except ValueError:
            print("Ingrese un número válido.")


def leer_texto(mensaje):
    while True:
        valor = input(mensaje).strip()
        if valor:
            return valor
        print("Este campo es obligatorio.")


def pausar():
    input("\nPresione ENTER para continuar...")


def calcular_hash(clave, salt):
    return hashlib.pbkdf2_hmac(
        "sha256",
        clave.encode("utf-8"),
        salt,
        ITERACIONES
    )


# ==========================================
# AUTENTICACIÓN
# ==========================================

def registrar_usuario():
    print("\n========== REGISTRO DE USUARIO ==========")

    nombre = leer_texto("Nombre completo: ")
    correo = leer_texto("Correo electrónico: ").lower()

    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", correo):
        print("El correo electrónico no tiene un formato válido.")
        return

    clave = input("Contraseña (mínimo 8 caracteres): ")

    if len(clave) < 8:
        print("La contraseña debe tener al menos 8 caracteres.")
        return

    telefono = input("Teléfono: ").strip()

    conexion = conectar()
    if conexion is None:
        print("No se pudo conectar con la base de datos.")
        return

    cursor = None

    try:
        cursor = conexion.cursor(dictionary=True)

        cursor.execute(
            "SELECT id FROM usuarios WHERE correo = %s",
            (correo,)
        )

        if cursor.fetchone():
            print("Ya existe una cuenta con ese correo.")
            return

        cursor.execute(
            "SELECT COUNT(*) AS cantidad FROM usuarios WHERE rol = %s",
            ("administrador",)
        )

        cantidad_admin = cursor.fetchone()["cantidad"]

        # La primera cuenta de administración se crea cuando
        # todavía no existe ningún administrador.
        rol = "administrador" if cantidad_admin == 0 else "cliente"

        salt = secrets.token_bytes(16)
        password_hash = calcular_hash(clave, salt)

        cursor.execute(
            """
            INSERT INTO usuarios
            (nombre, correo, salt, password_hash, rol, telefono, cargo)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            """,
            (
                nombre,
                correo,
                salt,
                password_hash,
                rol,
                telefono,
                "Administrador" if rol == "administrador" else None
            )
        )

        conexion.commit()

        print("\nCuenta creada correctamente.")
        print("Rol asignado:", rol)

    except Exception as error:
        conexion.rollback()
        print("No se pudo registrar el usuario:", error)

    finally:
        if cursor:
            cursor.close()
        conexion.close()


def iniciar_sesion():
    print("\n========== INICIO DE SESIÓN ==========")

    correo = input("Correo electrónico: ").strip().lower()
    clave = input("Contraseña: ")

    conexion = conectar()
    if conexion is None:
        print("No se pudo conectar con la base de datos.")
        return None

    cursor = None

    try:
        cursor = conexion.cursor(dictionary=True)

        cursor.execute(
            """
            SELECT id, nombre, correo, salt, password_hash, rol
            FROM usuarios
            WHERE correo = %s
            """,
            (correo,)
        )

        usuario = cursor.fetchone()

        if usuario is None:
            print("Correo o contraseña incorrectos.")
            return None

        intento = calcular_hash(clave, usuario["salt"])

        if not hmac.compare_digest(intento, usuario["password_hash"]):
            print("Correo o contraseña incorrectos.")
            return None

        print("\nBienvenido/a,", usuario["nombre"])
        return usuario

    except Exception as error:
        print("Error al iniciar sesión:", error)
        return None

    finally:
        if cursor:
            cursor.close()
        conexion.close()


# ==========================================
# GESTIÓN DE DESTINOS
# ==========================================

def menu_destinos():
    while True:
        print("\n========== GESTIÓN DE DESTINOS ==========")
        print("1. Registrar destino")
        print("2. Listar destinos")
        print("3. Modificar destino")
        print("4. Eliminar destino")
        print("0. Volver")

        opcion = input("Seleccione una opción: ").strip()

        if opcion == "1":
            nombre = leer_texto("Nombre: ")
            pais = leer_texto("País: ")
            descripcion = leer_texto("Descripción: ")
            costo = leer_decimal("Costo del destino: ")

            destino = Destino(
                None,
                nombre,
                pais,
                descripcion,
                costo
            )

            if OperacionesBD.registrarDestino(destino):
                print("Destino registrado correctamente.")

        elif opcion == "2":
            destinos = OperacionesBD.listarDestinos()

            print("\n========== DESTINOS ==========")

            if not destinos:
                print("No hay destinos registrados.")

            for destino in destinos:
                print(destino)

        elif opcion == "3":
            destinos = OperacionesBD.listarDestinos()

            if not destinos:
                print("No hay destinos para modificar.")
                continue

            for destino in destinos:
                print(destino)

            id_destino = leer_entero("ID del destino: ", 1)
            nombre = leer_texto("Nuevo nombre: ")
            pais = leer_texto("Nuevo país: ")
            descripcion = leer_texto("Nueva descripción: ")
            costo = leer_decimal("Nuevo costo: ")

            resultado = OperacionesBD.modificarDestino(
                id_destino,
                nombre,
                pais,
                descripcion,
                costo
            )

            print(
                "Destino modificado correctamente."
                if resultado else
                "No se pudo modificar el destino."
            )

        elif opcion == "4":
            destinos = OperacionesBD.listarDestinos()

            if not destinos:
                print("No hay destinos para eliminar.")
                continue

            for destino in destinos:
                print(destino)

            id_destino = leer_entero("ID del destino que desea eliminar: ", 1)

            confirmar = input(
                "¿Está seguro de eliminarlo? (s/n): "
            ).lower()

            if confirmar == "s":
                resultado = OperacionesBD.eliminarDestino(id_destino)

                print(
                    "Destino eliminado."
                    if resultado else
                    "No se pudo eliminar. Puede estar asociado a un paquete."
                )

        elif opcion == "0":
            break

        else:
            print("Opción no válida.")

        pausar()


# ==========================================
# GESTIÓN DE PAQUETES
# ==========================================

def menu_paquetes():
    while True:
        print("\n========== GESTIÓN DE PAQUETES ==========")
        print("1. Crear paquete turístico")
        print("2. Listar paquetes")
        print("3. Modificar paquete")
        print("4. Eliminar paquete")
        print("0. Volver")

        opcion = input("Seleccione una opción: ").strip()

        if opcion == "1":
            destinos = OperacionesBD.listarDestinos()

            if not destinos:
                print("Primero debe registrar destinos.")
                pausar()
                continue

            print("\nDestinos disponibles:")
            for destino in destinos:
                print(destino)

            nombre = leer_texto("Nombre del paquete: ")
            fecha_inicio = leer_texto("Fecha de inicio (AAAA-MM-DD): ")
            fecha_fin = leer_texto("Fecha de término (AAAA-MM-DD): ")

            try:
                inicio = datetime.strptime(fecha_inicio, "%Y-%m-%d").date()
                termino = datetime.strptime(fecha_fin, "%Y-%m-%d").date()

                if termino <= inicio:
                    print("La fecha de término debe ser posterior a la de inicio.")
                    pausar()
                    continue

            except ValueError:
                print("Formato de fecha incorrecto.")
                pausar()
                continue

            cupos = leer_entero("Cantidad de cupos: ", 1)
            precio_base = leer_decimal("Precio base: ")

            destinos_ids = []

            while True:
                id_destino = leer_entero(
                    "Ingrese ID del destino (0 para terminar): ",
                    0
                )

                if id_destino == 0:
                    break

                if any(d["id"] == id_destino for d in destinos):
                    if id_destino not in destinos_ids:
                        destinos_ids.append(id_destino)
                    else:
                        print("Ese destino ya fue seleccionado.")
                else:
                    print("El ID no corresponde a un destino registrado.")

            if not destinos_ids:
                print("Debe seleccionar al menos un destino.")
                pausar()
                continue

            resultado = OperacionesBD.registrarPaquete(
                nombre,
                fecha_inicio,
                fecha_fin,
                cupos,
                precio_base,
                destinos_ids
            )

            if resultado:
                print("Paquete creado. ID:", resultado)
            else:
                print("No se pudo crear el paquete.")

        elif opcion == "2":
            paquetes = OperacionesBD.listarPaquetes()

            print("\n========== PAQUETES TURÍSTICOS ==========")

            if not paquetes:
                print("No hay paquetes registrados.")

            for paquete in paquetes:
                print(paquete)

        elif opcion == "3":
            paquetes = OperacionesBD.listarPaquetes()

            if not paquetes:
                print("No hay paquetes para modificar.")
                pausar()
                continue

            for paquete in paquetes:
                print(paquete)

            id_paquete = leer_entero("ID del paquete: ", 1)
            nombre = leer_texto("Nuevo nombre: ")
            fecha_inicio = leer_texto("Nueva fecha de inicio (AAAA-MM-DD): ")
            fecha_fin = leer_texto("Nueva fecha de término (AAAA-MM-DD): ")

            try:
                inicio = datetime.strptime(fecha_inicio, "%Y-%m-%d").date()
                termino = datetime.strptime(fecha_fin, "%Y-%m-%d").date()

                if termino <= inicio:
                    print("La fecha de término debe ser posterior a la de inicio.")
                    pausar()
                    continue

            except ValueError:
                print("Formato de fecha incorrecto.")
                pausar()
                continue

            cupos = leer_entero("Nueva cantidad de cupos: ", 1)
            precio_base = leer_decimal("Nuevo precio base: ")

            resultado = OperacionesBD.modificarPaquete(
                id_paquete,
                nombre,
                fecha_inicio,
                fecha_fin,
                cupos,
                precio_base
            )

            print(
                "Paquete modificado correctamente."
                if resultado else
                "No se pudo modificar el paquete."
            )

        elif opcion == "4":
            paquetes = OperacionesBD.listarPaquetes()

            if not paquetes:
                print("No hay paquetes para eliminar.")
                pausar()
                continue

            for paquete in paquetes:
                print(paquete)

            id_paquete = leer_entero("ID del paquete: ", 1)

            confirmar = input(
                "¿Está seguro de eliminarlo? (s/n): "
            ).lower()

            if confirmar == "s":
                resultado = OperacionesBD.eliminarPaquete(id_paquete)

                print(
                    "Paquete eliminado."
                    if resultado else
                    "No se pudo eliminar. Puede tener reservas asociadas."
                )

        elif opcion == "0":
            break

        else:
            print("Opción no válida.")

        pausar()


# ==========================================
# CONSULTAR PAQUETES Y REALIZAR RESERVAS
# ==========================================

def consultar_paquetes():
    paquetes = OperacionesBD.listarPaquetes()

    print("\n========== PAQUETES DISPONIBLES ==========")

    if not paquetes:
        print("No hay paquetes disponibles.")
        return

    for paquete in paquetes:
        print(paquete)


def realizar_reserva(usuario):
    consultar_paquetes()

    paquetes = OperacionesBD.listarPaquetes()

    if not paquetes:
        return

    id_paquete = leer_entero(
        "\nIngrese el ID del paquete que desea reservar: ",
        1
    )

    paquete_seleccionado = next(
        (p for p in paquetes if p["id"] == id_paquete),
        None
    )

    if paquete_seleccionado is None:
        print("El paquete seleccionado no existe.")
        return

    cantidad = leer_entero("Cantidad de personas: ", 1)

    conexion = conectar()
    if conexion is None:
        print("No se pudo conectar con la base de datos.")
        return

    cursor = None

    try:
        cursor = conexion.cursor(dictionary=True)

        cursor.execute(
            """
            SELECT
                p.id,
                p.precio_base,
                p.cupos,
                COALESCE(SUM(d.costo), 0) AS costo_destinos
            FROM paquetes p
            LEFT JOIN paquete_destino pd
                ON p.id = pd.paquete_id
            LEFT JOIN destinos d
                ON pd.destino_id = d.id
            WHERE p.id = %s
            GROUP BY p.id, p.precio_base, p.cupos
            """,
            (id_paquete,)
        )

        datos = cursor.fetchone()

        if datos is None:
            print("No se encontró el paquete.")
            return

        if datos["cupos"] < cantidad:
            print("No hay suficientes cupos disponibles.")
            return

        costo_persona = (
            float(datos["precio_base"]) +
            float(datos["costo_destinos"])
        )

        total = costo_persona * cantidad

        print(f"\nCosto por persona: ${costo_persona:,.0f}")
        print(f"Total de la reserva: ${total:,.0f}")

        confirmar = input("¿Confirmar reserva? (s/n): ").lower()

        if confirmar == "s":
            resultado = OperacionesBD.registrarReserva(
                usuario["id"],
                id_paquete,
                cantidad,
                total
            )

            if resultado:
                print("Reserva realizada correctamente.")
                print("Número de reserva:", resultado)
            else:
                print("No se pudo completar la reserva.")

    except Exception as error:
        print("Error al realizar la reserva:", error)

    finally:
        if cursor:
            cursor.close()
        conexion.close()


def consultar_historial(usuario):
    historial = OperacionesBD.consultarHistorial(usuario["id"])

    print("\n========== HISTORIAL DE RESERVAS ==========")

    if not historial:
        print("No tienes reservas registradas.")
        return

    for reserva in historial:
        print(reserva)


# ==========================================
# MENÚS DEL SISTEMA
# ==========================================

def menu_administrador(usuario):
    while True:
        print("\n===================================")
        print("       VIAJES AVENTURA")
        print("       MENÚ ADMINISTRADOR")
        print("===================================")
        print("1. Gestionar destinos")
        print("2. Gestionar paquetes turísticos")
        print("3. Consultar reservas de clientes")
        print("4. Cerrar sesión")

        opcion = input("Seleccione una opción: ").strip()

        if opcion == "1":
            menu_destinos()

        elif opcion == "2":
            menu_paquetes()

        elif opcion == "3":
            consultar_reservas_administrador()

        elif opcion == "4":
            print("Sesión cerrada.")
            break

        else:
            print("Opción no válida.")


def consultar_reservas_administrador():
    conexion = conectar()

    if conexion is None:
        print("No se pudo conectar con la base de datos.")
        return

    cursor = None

    try:
        cursor = conexion.cursor(dictionary=True)

        cursor.execute(
            """
            SELECT
                r.id,
                u.nombre AS cliente,
                p.nombre AS paquete,
                r.cantidad_personas,
                r.total,
                r.estado,
                r.fecha_reserva
            FROM reservas r
            INNER JOIN usuarios u ON r.usuario_id = u.id
            INNER JOIN paquetes p ON r.paquete_id = p.id
            ORDER BY r.fecha_reserva DESC
            """
        )

        reservas = cursor.fetchall()

        print("\n========== RESERVAS DE CLIENTES ==========")

        if not reservas:
            print("No existen reservas registradas.")

        for reserva in reservas:
            print(reserva)

    except Exception as error:
        print("Error al consultar reservas:", error)

    finally:
        if cursor:
            cursor.close()
        conexion.close()


def menu_cliente(usuario):
    while True:
        print("\n===================================")
        print("       VIAJES AVENTURA")
        print("       MENÚ CLIENTE")
        print("===================================")
        print("1. Consultar paquetes")
        print("2. Realizar reserva")
        print("3. Consultar historial")
        print("4. Cerrar sesión")

        opcion = input("Seleccione una opción: ").strip()

        if opcion == "1":
            consultar_paquetes()
            pausar()

        elif opcion == "2":
            realizar_reserva(usuario)
            pausar()

        elif opcion == "3":
            consultar_historial(usuario)
            pausar()

        elif opcion == "4":
            print("Sesión cerrada.")
            break

        else:
            print("Opción no válida.")
            pausar()


# ==========================================
# PROGRAMA PRINCIPAL
# ==========================================

def main():
    while True:
        print("\n===================================")
        print("         VIAJES AVENTURA")
        print("===================================")
        print("1. Iniciar sesión")
        print("2. Registrarse")
        print("0. Salir")

        opcion = input("Seleccione una opción: ").strip()

        if opcion == "1":
            usuario = iniciar_sesion()

            if usuario:
                if usuario["rol"] == "administrador":
                    menu_administrador(usuario)

                elif usuario["rol"] == "cliente":
                    menu_cliente(usuario)

                else:
                    print("El rol de usuario no es válido.")

        elif opcion == "2":
            registrar_usuario()

        elif opcion == "0":
            print("\nGracias por utilizar Viajes Aventura.")
            break

        else:
            print("Opción no válida.")


if __name__ == "__main__":
    main()
