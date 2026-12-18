
from datetime import date, datetime


class Reserva:
    """Representa una reserva de un cliente para un paquete turistico."""

    def __init__(self, id, cliente, paquete, cantidadPersonas,
                 fechaReserva=None, estado="pendiente"):

        self.__id = id
        self.__cliente = cliente
        self.__paquete = paquete
        self.__cantidadPersonas = int(cantidadPersonas)
        self.__fechaReserva = fechaReserva or date.today()
        self.__estado = estado

        if self.__cantidadPersonas <= 0:
            raise ValueError("La cantidad de personas debe ser mayor a cero.")

    def calcularTotal(self):
        return self.__paquete.calcularCosto() * self.__cantidadPersonas

    def confirmar(self):
        if self.__estado == "cancelada":
            raise ValueError("No se puede confirmar una reserva cancelada.")

        self.__estado = "confirmada"

    def cancelar(self):
        if self.__estado == "cancelada":
            return False

        if self.__estado == "confirmada":
            self.__paquete.liberarCupos(self.__cantidadPersonas)

        self.__estado = "cancelada"
        return True

    def mostrarInformacion(self):
        return {
            "id": self.__id,
            "cliente": self.__cliente.nombre,
            "paquete": self.__paquete.nombre,
            "personas": self.__cantidadPersonas,
            "total": self.calcularTotal(),
            "estado": self.__estado,
            "fecha": self.__fechaReserva
        }

    @property
    def id(self):
        return self.__id

    @property
    def cliente(self):
        return self.__cliente

    @property
    def paquete(self):
        return self.__paquete

    @property
    def cantidadPersonas(self):
        return self.__cantidadPersonas

    @property
    def estado(self):
        return self.__estado

    @property
    def fechaReserva(self):
        return self.__fechaReserva
