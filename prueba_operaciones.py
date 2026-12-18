from modelos.destino import Destino
from servicios.operaciones_bd import OperacionesBD


def probar_destinos():

    print("\n========== SISTEMA DE PRUEBAS ==========")

    # 1. Registrar un destino
    print("\n1. REGISTRAR DESTINO")

    destino = Destino(
        None,
        "Torres del Paine",
        "Chile",
        "Parque nacional",
        150000
    )

    OperacionesBD.registrarDestino(destino)

    # 2. Consultar destinos
    print("\n2. CONSULTAR DESTINOS")

    destinos = OperacionesBD.listarDestinos()

    for elemento in destinos:
        print(elemento)

    # 3. Modificar el primer destino
    print("\n3. MODIFICAR DESTINO")

    if destinos:
        id_destino = destinos[0]["id"]

        resultado = OperacionesBD.modificarDestino(
            id_destino,
            "Torres del Paine",
            "Chile",
            "Parque nacional actualizado",
            180000
        )

        if resultado:
            print("Destino modificado correctamente.")

    # 4. Consultar nuevamente
    print("\n4. VERIFICAR MODIFICACION")

    destinos = OperacionesBD.listarDestinos()

    for elemento in destinos:
        print(elemento)

    print("\n========== FIN DE LAS PRUEBAS ==========")


if __name__ == "__main__":
    probar_destinos()