from modelos.persona import Persona
from modelos.reserva import Reserva


class Cliente(Persona):
    """Representa a un cliente de la agencia de viajes."""

    def __init__(self, id, nombre, correo, telefono="",
                 password=None, salt=None, password_hash=None):

        super().__init__(
            id, nombre, correo, password, salt, password_hash
        )

        self.__telefono = telefono
        self.__reservas = []

    def obtenerRol(self):
        return "cliente"

    def realizarReserva(self, paquete, cantidadPersonas):
        cantidadPersonas = int(cantidadPersonas)

        if cantidadPersonas <= 0:
            raise ValueError("La cantidad de personas debe ser mayor a cero.")

        if not paquete.verificarDisponibilidad(cantidadPersonas):
            raise ValueError("No hay suficientes cupos disponibles.")

        reserva = Reserva(
            None,
            self,
            paquete,
            cantidadPersonas
        )

        paquete.reservarCupos(cantidadPersonas)
        reserva.confirmar()

        self.__reservas.append(reserva)

        return reserva

    def consultarHistorial(self):
        return [
            reserva.mostrarInformacion()
            for reserva in self.__reservas
        ]

    @property
    def telefono(self):
        return self.__telefono

    @telefono.setter
    def telefono(self, valor):
        self.__telefono = valor

    @property
    def reservas(self):
        return self.__reservas.copy()
