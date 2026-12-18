
class Destino:
    """Representa un destino turistico."""

    def __init__(self, id, nombre, pais, descripcion, costo):
        self.__id = id
        self.__nombre = nombre
        self.__pais = pais
        self.__descripcion = descripcion
        self.__costo = float(costo)

        self.validarDatos()

    def validarDatos(self):
        if not self.__nombre.strip():
            raise ValueError("El nombre del destino es obligatorio.")

        if not self.__pais.strip():
            raise ValueError("El pais es obligatorio.")

        if self.__costo < 0:
            raise ValueError("El costo no puede ser negativo.")

    def modificar(self, nombre, pais, descripcion, costo):
        if not nombre.strip() or not pais.strip():
            raise ValueError("Nombre y pais son obligatorios.")

        if float(costo) < 0:
            raise ValueError("El costo no puede ser negativo.")

        self.__nombre = nombre
        self.__pais = pais
        self.__descripcion = descripcion
        self.__costo = float(costo)

    def mostrarInformacion(self):
        return {
            "id": self.__id,
            "nombre": self.__nombre,
            "pais": self.__pais,
            "descripcion": self.__descripcion,
            "costo": self.__costo
        }

    @property
    def id(self):
        return self.__id

    @property
    def nombre(self):
        return self.__nombre

    @property
    def pais(self):
        return self.__pais

    @property
    def descripcion(self):
        return self.__descripcion

    @property
    def costo(self):
        return self.__costo
