from excepciones import ErrorValidacion
from reservas import GestorSoftwareFJ
from servicios import AlquilerEquipo, AsesoriaEspecializada, ReservaSala


def simular_sistema_software_fj() -> None:
    """Ejecuta al menos 10 operaciones completas (válidas e inválidas) sin base de datos."""
    gestor = GestorSoftwareFJ()
    print("=== INICIO DE SIMULACIÓN - SOFTWARE FJ ===\n")

    # 1. Registro válido de cliente 1
    c1 = gestor.registrar_cliente("CLI-01", "Laura Gómez", "laura.gomez@empresa.com", "10203040")
    print("Op 1 (Cliente válido):", c1.resumen() if c1 else "Falló")

    # 2. Registro válido de cliente 2
    c2 = gestor.registrar_cliente("CLI-02", "Carlos Ruiz", "carlos.ruiz@correo.co", "98765432")
    print("Op 2 (Cliente válido):", c2.resumen() if c2 else "Falló")

    # 3. Registro inválido de cliente (correo mal formado)
    c_malo = gestor.registrar_cliente("CLI-03", "Andrés", "correo_sin_arroba", "112233")
    print("Op 3 (Cliente inválido):", "Rechazado correctamente" if not c_malo else "Error")

    # 4. Registro de servicio válido: Sala
    sala_a = ReservaSala("SRV-SALA-1", "Sala Ejecutiva A", 85000, capacidad_personas=10, disponible=True)
    gestor.registrar_servicio(sala_a)
    print("Op 4 (Servicio Sala):", sala_a.describir())

    # 5. Registro de servicio válido: Alquiler de equipo
    equipo_nb = AlquilerEquipo(
        "SRV-EQ-1", "Portátiles Desarrollador", 60000, unidades_disponibles=5, disponible=True
    )
    gestor.registrar_servicio(equipo_nb)
    print("Op 5 (Servicio Equipo):", equipo_nb.describir())

    # 6. Registro de servicios: Asesoría disponible y Sala no disponible
    asesoria_ia = AsesoriaEspecializada(
        "SRV-ASE-1", "Arquitectura de Software", 140000, especialidad="Cloud & Backend", disponible=True
    )
    sala_mant = ReservaSala(
        "SRV-SALA-2", "Auditorio Principal", 120000, capacidad_personas=50, disponible=False
    )
    gestor.registrar_servicio(asesoria_ia)
    gestor.registrar_servicio(sala_mant)
    print("Op 6 (Servicios registrados):", asesoria_ia.describir(), "|", sala_mant.describir())

    # 7. Registro de servicio inválido (tarifa base cero/negativa)
    try:
        servicio_invalido = ReservaSala("SRV-ERR", "Sala Inválida", 0, capacidad_personas=4)
        gestor.registrar_servicio(servicio_invalido)
        print("Op 7 (Servicio inválido): No debería llegar aquí")
    except ErrorValidacion as err:
        gestor.logger.error(f"Op 7 - Error al crear servicio inválido: {err}")
        print("Op 7 (Servicio inválido): Error controlado ->", err)

    # 8. Reserva exitosa de sala (3 horas)
    r1 = gestor.crear_y_confirmar_reserva("RES-01", "CLI-01", "SRV-SALA-1", 3)
    print("Op 8 (Reserva exitosa sala):", r1.resumen() if r1 else "Falló")

    # 9. Reserva exitosa de alquiler de equipo con descuento (10%) e impuesto (19%)
    r2 = gestor.crear_y_confirmar_reserva(
        "RES-02", "CLI-02", "SRV-EQ-1", 4, descuento=0.10, impuesto=0.19
    )
    print("Op 9 (Reserva exitosa equipo con descuento):", r2.resumen() if r2 else "Falló")

    # 10. Reserva fallida por servicio no disponible
    r3 = gestor.crear_y_confirmar_reserva("RES-03", "CLI-01", "SRV-SALA-2", 2)
    print("Op 10 (Reserva servicio no disponible):", "Falló controladamente" if not r3 else "Error")

    # 11. Reserva fallida por cantidad inválida (encadenamiento de excepciones)
    r4 = gestor.crear_y_confirmar_reserva("RES-04", "CLI-02", "SRV-ASE-1", "dos_horas")
    print("Op 11 (Reserva cantidad inválida):", "Falló controladamente" if not r4 else "Error")

    # 12. Cancelación válida de RES-01 y luego intento inválido de confirmar RES-01 ya cancelada
    cancelo = gestor.cancelar_reserva("RES-01", "Cambio de agenda del cliente")
    print("Op 12a (Cancelar RES-01):", "Cancelada" if cancelo else "No cancelada")

    try:
        if r1 is not None:
            r1.confirmar()
    except Exception as err:
        gestor.logger.error(f"Op 12b - Intento inválido tras cancelar RES-01: {err}")
        print("Op 12b (Confirmar reserva cancelada): Error controlado ->", err)

    print("\n=== RESUMEN FINAL EN MEMORIA (SIN BASE DE DATOS) ===")
    print(f"Total clientes válidos: {len(gestor.clientes)}")
    print(f"Total servicios válidos: {len(gestor.servicios)}")
    print(f"Total reservas registradas: {len(gestor.reservas)}")
    for res in gestor.reservas:
        print("  -", res.resumen())
    print("\nRevisa el archivo 'registro_software_fj.log' en la carpeta software_fj.")


if __name__ == "__main__":
    simular_sistema_software_fj()