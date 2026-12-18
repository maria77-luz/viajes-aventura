
from modelos.persona import Persona
from modelos.destino import Destino
from modelos.paquete import PaqueteTuristico


class Administrador(Persona):
    """Representa al administrador del sistema."""

    def __init__(self, id, nombre, correo, cargo="Administrador",
                 password=None, salt=None, password_hash=None):

        super().__init__(
            id, nombre, correo, password, salt, password_hash
        )

        self.__cargo = cargo

    def obtenerRol(self):
        return "administrador"

    def crearDestino(self, nombre, pais, descripcion, costo):
        return Destino(
            None, nombre, pais, descripcion, costo
        )

    def modificarDestino(self, destino, nombre, pais,
                         descripcion, costo):

        destino.modificar(
            nombre, pais, descripcion, costo
        )

        return destino

    def eliminarDestino(self, destino, paquetes):
        for paquete in paquetes:
            if destino in paquete.destinos:
                paquete.eliminarDestino(destino)

        return True

    def crearPaquete(self, nombre, fechaInicio, fechaFin,
                     cupos, precioBase, destinos):

        paquete = PaqueteTuristico(
            None,
            nombre,
            fechaInicio,
            fechaFin,
            cupos,
            precioBase
        )

        for destino in destinos:
            paquete.agregarDestino(destino)

        return paquete

    @property
    def cargo(self):
        return self.__cargo
