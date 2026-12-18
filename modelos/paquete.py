
from datetime import date


class PaqueteTuristico:
    """Representa un paquete turistico con varios destinos."""

    def __init__(self, id, nombre, fechaInicio, fechaFin,
                 cupos, precioBase):

        self.__id = id
        self.__nombre = nombre
        self.__fechaInicio = self.convertirFecha(fechaInicio)
        self.__fechaFin = self.convertirFecha(fechaFin)
        self.__cupos = int(cupos)
        self.__precioBase = float(precioBase)
        self.__destinos = []
        self.__reservas = 0

        self.validarDatos()

    def convertirFecha(self, fecha):
        if isinstance(fecha, date):
            return fecha
        return date.fromisoformat(fecha)

    def validarDatos(self):
        if not self.__nombre.strip():
            raise ValueError("El nombre del paquete es obligatorio.")

        if self.__fechaFin <= self.__fechaInicio:
            raise ValueError("La fecha de fin debe ser posterior al inicio.")

        if self.__cupos <= 0:
            raise ValueError("Los cupos deben ser mayores a cero.")

        if self.__precioBase < 0:
            raise ValueError("El precio base no puede ser negativo.")

    def agregarDestino(self, destino):
        if destino not in self.__destinos:
            self.__destinos.append(destino)

    def eliminarDestino(self, destino):
        if destino in self.__destinos:
            self.__destinos.remove(destino)
            return True
        return False

    def calcularCosto(self):
        total = self.__precioBase

        for destino in self.__destinos:
            total += destino.costo

        return total

    def verificarDisponibilidad(self, cantidad):
        return (
            cantidad > 0
            and self.__reservas + cantidad <= self.__cupos
        )

    def reservarCupos(self, cantidad):
        if not self.verificarDisponibilidad(cantidad):
            raise ValueError("No hay suficientes cupos disponibles.")

        self.__reservas += cantidad

    def liberarCupos(self, cantidad):
        if cantidad <= 0 or cantidad > self.__reservas:
            raise ValueError("Cantidad de cupos no valida.")

        self.__reservas -= cantidad

    @property
    def id(self):
        return self.__id

    @property
    def nombre(self):
        return self.__nombre

    @property
    def cupos(self):
        return self.__cupos - self.__reservas

    @property
    def destinos(self):
        return self.__destinos.copy()

    @property
    def fechaInicio(self):
        return self.__fechaInicio

    @property
    def fechaFin(self):
        return self.__fechaFin

    @property
    def precioBase(self):
        return self.__precioBase
