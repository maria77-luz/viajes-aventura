
from base_datos.conexion import conectar
from modelos.cliente import Cliente
from modelos.administrador import Administrador


class Autenticacion:
    """Gestiona el registro y acceso seguro de usuarios."""

    MAX_INTENTOS = 2

    def __init__(self):
        self.intentosFallidos = {}
        self.usuarioActual = None

    def registrarUsuario(self, nombre, correo, clave,
                         telefono="", rol="cliente", cargo=""):

        conexion = conectar()

        if conexion is None:
            return False

        try:
            cursor = conexion.cursor()

            salt = __import__("secrets").token_bytes(16)

            password_hash = __import__("hashlib").pbkdf2_hmac(
                "sha256",
                clave.encode("utf-8"),
                salt,
                600_000
            )

            consulta = """
                INSERT INTO usuarios
                (nombre, correo, salt, password_hash, rol, telefono, cargo)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """

            cursor.execute(
                consulta,
                (nombre, correo, salt, password_hash,
                 rol, telefono, cargo)
            )

            conexion.commit()
            print("Usuario registrado correctamente.")
            return True

        except Exception as error:
            conexion.rollback()
            print("Error al registrar usuario:", error)
            return False

        finally:
            cursor.close()
            conexion.close()

    def iniciarSesion(self, correo, clave):

        if self.intentosFallidos.get(correo, 0) >= self.MAX_INTENTOS:
            print("Acceso bloqueado por intentos fallidos.")
            return None

        conexion = conectar()

        if conexion is None:
            return None

        cursor = None

        try:
            cursor = conexion.cursor(dictionary=True)

            consulta = """
                SELECT * FROM usuarios WHERE correo = %s
            """

            cursor.execute(consulta, (correo,))
            usuario = cursor.fetchone()

            if usuario is None:
                self.intentosFallidos[correo] = (
                    self.intentosFallidos.get(correo, 0) + 1
                )
                print("Credenciales incorrectas.")
                return None

            import hashlib
            import hmac

            intento = hashlib.pbkdf2_hmac(
                "sha256",
                clave.encode("utf-8"),
                usuario["salt"],
                600_000
            )

            if not hmac.compare_digest(
                intento, usuario["password_hash"]
            ):
                self.intentosFallidos[correo] = (
                    self.intentosFallidos.get(correo, 0) + 1
                )
                print("Credenciales incorrectas.")
                return None

            self.intentosFallidos.pop(correo, None)

            if usuario["rol"] == "administrador":
                self.usuarioActual = Administrador(
                    usuario["id"],
                    usuario["nombre"],
                    usuario["correo"],
                    usuario["cargo"] or "Administrador",
                    salt=usuario["salt"],
                    password_hash=usuario["password_hash"]
                )
            else:
                self.usuarioActual = Cliente(
                    usuario["id"],
                    usuario["nombre"],
                    usuario["correo"],
                    usuario["telefono"] or "",
                    salt=usuario["salt"],
                    password_hash=usuario["password_hash"]
                )

            print("Inicio de sesión exitoso.")
            return self.usuarioActual

        except Exception as error:
            print("Error al iniciar sesión:", error)
            return None

        finally:
            if cursor is not None:
                cursor.close()
            conexion.close()

    def cerrarSesion(self):
        self.usuarioActual = None
        print("Sesión cerrada correctamente.")
