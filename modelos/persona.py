
import hashlib
import hmac
import secrets
from abc import ABC, abstractmethod


class Persona(ABC):
    """Clase abstracta que representa a una persona."""

    ITERACIONES = 600_000

    def __init__(self, id, nombre, correo, password=None,
                 salt=None, password_hash=None):

        self.__id = id
        self.__nombre = nombre
        self.__correo = correo

        if password is not None:
            self.__salt = secrets.token_bytes(16)
            self.__password_hash = self.__derivar(password)
        else:
            self.__salt = salt
            self.__password_hash = password_hash

    def __derivar(self, clave):
        return hashlib.pbkdf2_hmac(
            "sha256",
            clave.encode("utf-8"),
            self.__salt,
            self.ITERACIONES
        )

    def verificarPassword(self, clave):
        if self.__salt is None or self.__password_hash is None:
            return False

        intento = self.__derivar(clave)

        return hmac.compare_digest(
            intento,
            self.__password_hash
        )

    def cambiarPassword(self, nueva):
        self.__salt = secrets.token_bytes(16)
        self.__password_hash = self.__derivar(nueva)

    @abstractmethod
    def obtenerRol(self):
        pass

    @property
    def id(self):
        return self.__id

    @property
    def nombre(self):
        return self.__nombre

    @property
    def correo(self):
        return self.__correo

    @property
    def salt(self):
        return self.__salt

    @property
    def passwordHash(self):
        return self.__password_hash
