from entidades import Cliente
from excepciones import (
    ErrorCalculoCosto,
    ErrorOperacionReserva,
    ErrorServicioNoDisponible,
    ErrorValidacion,
)
from logger_config import crear_logger
from servicios import Servicio


class Reserva:
    """Representa una reserva hecha por un cliente sobre un servicio."""

    ESTADOS_VALIDOS = ("PENDIENTE", "CONFIRMADA", "CANCELADA")

    def __init__(
        self,
        id_reserva: str,
        cliente: Cliente,
        servicio: Servicio,
        cantidad: int,
        descuento: float = 0.0,
        impuesto: float = 0.19,
    ) -> None:
        if not isinstance(id_reserva, str) or not id_reserva.strip():
            raise ErrorValidacion("El ID de la reserva no puede estar vacío.")
        if not isinstance(cliente, Cliente):
            raise ErrorValidacion("La reserva requiere un objeto Cliente válido.")
        if not isinstance(servicio, Servicio):
            raise ErrorValidacion("La reserva requiere un objeto Servicio válido.")
        if not servicio.disponible:
            raise ErrorServicioNoDisponible(
                f"El servicio '{servicio.nombre}' (ID: {servicio.id_servicio}) no está disponible."
            )

        # Valida cantidad y calcula el costo inicial usando la lógica del servicio
        servicio.validar_parametros(cantidad)
        costo_calculado = servicio.calcular_costo(
            cantidad, descuento=descuento, impuesto=impuesto
        )

        self._id_reserva = id_reserva.strip()
        self._cliente = cliente
        self._servicio = servicio
        self._cantidad = cantidad
        self._descuento = float(descuento)
        self._impuesto = float(impuesto)
        self._costo_total = costo_calculado
        self._estado = "PENDIENTE"

    @property
    def id_reserva(self) -> str:
        return self._id_reserva

    @property
    def cliente(self) -> Cliente:
        return self._cliente

    @property
    def servicio(self) -> Servicio:
        return self._servicio

    @property
    def cantidad(self) -> int:
        return self._cantidad

    @property
    def costo_total(self) -> float:
        return self._costo_total

    @property
    def estado(self) -> str:
        return self._estado

    def procesar(self) -> float:
        """Recalcula y valida el costo total de la reserva si está pendiente."""
        if self._estado == "CANCELADA":
            raise ErrorOperacionReserva(
                f"No se puede procesar la reserva '{self._id_reserva}' porque está CANCELADA."
            )
        if not self._servicio.disponible:
            raise ErrorServicioNoDisponible(
                f"El servicio '{self._servicio.nombre}' dejó de estar disponible."
            )

        self._costo_total = self._servicio.calcular_costo(
            self._cantidad, descuento=self._descuento, impuesto=self._impuesto
        )
        return self._costo_total

    def confirmar(self) -> str:
        """Confirma una reserva pendiente."""
        if self._estado == "CANCELADA":
            raise ErrorOperacionReserva(
                f"No se puede confirmar la reserva '{self._id_reserva}' porque fue CANCELADA."
            )
        if self._estado == "CONFIRMADA":
            raise ErrorOperacionReserva(
                f"La reserva '{self._id_reserva}' ya se encuentra CONFIRMADA."
            )

        self.procesar()
        self._estado = "CONFIRMADA"
        return (
            f"Reserva {self._id_reserva} CONFIRMADA para {self._cliente.nombre} "
            f"({self._servicio.nombre}) - Total: ${self._costo_total:,.2f}"
        )

    def cancelar(self, motivo: str = "Cancelación solicitada") -> str:
        """Cancela la reserva si no ha sido cancelada previamente."""
        if self._estado == "CANCELADA":
            raise ErrorOperacionReserva(
                f"La reserva '{self._id_reserva}' ya estaba CANCELADA."
            )
        if not isinstance(motivo, str) or not motivo.strip():
            raise ErrorValidacion("Debe indicar un motivo válido para cancelar la reserva.")

        self._estado = "CANCELADA"
        return f"Reserva {self._id_reserva} CANCELADA. Motivo: {motivo.strip()}"

    def resumen(self) -> str:
        return (
            f"Reserva [{self._id_reserva}] | Estado: {self._estado} | "
            f"Cliente: {self._cliente.nombre} | Servicio: {self._servicio.nombre} | "
            f"Cantidad: {self._cantidad} | Total: ${self._costo_total:,.2f}"
        )


class GestorSoftwareFJ:
    """Gestiona clientes, servicios y reservas en listas internas (sin base de datos)."""

    def __init__(self) -> None:
        self.clientes: list[Cliente] = []
        self.servicios: list[Servicio] = []
        self.reservas: list[Reserva] = []
        self.logger = crear_logger()

    def buscar_cliente(self, id_cliente: str) -> Cliente:
        for cliente in self.clientes:
            if cliente.id_entidad == id_cliente:
                return cliente
        raise ErrorValidacion(f"No existe un cliente con ID '{id_cliente}'.")

    def buscar_servicio(self, id_servicio: str) -> Servicio:
        for servicio in self.servicios:
            if servicio.id_servicio == id_servicio:
                return servicio
        raise ErrorServicioNoDisponible(f"No existe un servicio con ID '{id_servicio}'.")

    def buscar_reserva(self, id_reserva: str) -> Reserva:
        for reserva in self.reservas:
            if reserva.id_reserva == id_reserva:
                return reserva
        raise ErrorOperacionReserva(f"No existe una reserva con ID '{id_reserva}'.")

    def registrar_cliente(
        self, id_entidad: str, nombre: str, correo: str, documento: str
    ) -> Cliente | None:
        """Registra un cliente usando try/except/else/finally."""
        cliente_creado = None
        try:
            if any(c.id_entidad == id_entidad for c in self.clientes):
                raise ErrorValidacion(f"Ya existe un cliente registrado con ID '{id_entidad}'.")
            cliente_creado = Cliente(id_entidad, nombre, correo, documento)
            self.clientes.append(cliente_creado)
        except ErrorValidacion as err:
            self.logger.error(f"Error al registrar cliente '{id_entidad}': {err}")
        else:
            self.logger.info(f"Cliente registrado correctamente: {cliente_creado.resumen()}")
        finally:
            self.logger.info(f"Fin de intento de registro de cliente '{id_entidad}'.")
        return cliente_creado

    def registrar_servicio(self, servicio: Servicio) -> Servicio | None:
        """Registra una instancia de Servicio en la lista interna."""
        registrado = None
        try:
            if not isinstance(servicio, Servicio):
                raise ErrorValidacion("Solo se pueden registrar objetos que hereden de Servicio.")
            if any(s.id_servicio == servicio.id_servicio for s in self.servicios):
                raise ErrorValidacion(
                    f"Ya existe un servicio registrado con ID '{servicio.id_servicio}'."
                )
            self.servicios.append(servicio)
            registrado = servicio
        except ErrorValidacion as err:
            self.logger.error(f"Error al registrar servicio: {err}")
        else:
            self.logger.info(f"Servicio registrado correctamente: {registrado.describir()}")
        finally:
            self.logger.info("Fin de intento de registro de servicio.")
        return registrado

    def crear_y_confirmar_reserva(
        self,
        id_reserva: str,
        id_cliente: str,
        id_servicio: str,
        cantidad_texto_o_num,
        descuento: float = 0.0,
        impuesto: float = 0.19,
        confirmar_inmediatamente: bool = True,
    ) -> Reserva | None:
        """Crea y opcionalmente confirma una reserva, con encadenamiento de excepciones."""
        reserva_creada = None
        try:
            # Encadenamiento de excepciones: si la cantidad no puede convertirse a entero,
            # lanzamos ErrorValidacion conservando el ValueError/TypeError original.
            try:
                if isinstance(cantidad_texto_o_num, bool):
                    raise ValueError("La cantidad no puede ser booleana.")
                cantidad = int(cantidad_texto_o_num)
            except (ValueError, TypeError) as exc:
                raise ErrorValidacion(
                    f"Cantidad/duración inválida '{cantidad_texto_o_num}' en reserva '{id_reserva}'."
                ) from exc

            cliente = self.buscar_cliente(id_cliente)
            servicio = self.buscar_servicio(id_servicio)
            reserva_creada = Reserva(
                id_reserva=id_reserva,
                cliente=cliente,
                servicio=servicio,
                cantidad=cantidad,
                descuento=descuento,
                impuesto=impuesto,
            )
            if confirmar_inmediatamente:
                mensaje_confirmacion = reserva_creada.confirmar()
                self.logger.info(mensaje_confirmacion)

            self.reservas.append(reserva_creada)
        except (
            ErrorValidacion,
            ErrorServicioNoDisponible,
            ErrorOperacionReserva,
            ErrorCalculoCosto,
        ) as err:
            causa = f" (Causa original: {err.__cause__})" if err.__cause__ else ""
            self.logger.error(f"Fallo en reserva '{id_reserva}': {err}{causa}")
        else:
            self.logger.info(f"Reserva registrada en sistema: {reserva_creada.resumen()}")
        finally:
            self.logger.info(f"Fin de procesamiento de reserva '{id_reserva}'.")

        return reserva_creada

    def cancelar_reserva(self, id_reserva: str, motivo: str = "Cancelación por usuario") -> bool:
        """Cancela una reserva existente registrando el resultado."""
        cancelada = False
        try:
            reserva = self.buscar_reserva(id_reserva)
            mensaje = reserva.cancelar(motivo)
            cancelada = True
        except (ErrorOperacionReserva, ErrorValidacion) as err:
            self.logger.error(f"Error al cancelar reserva '{id_reserva}': {err}")
        else:
            self.logger.info(mensaje)
        finally:
            self.logger.info(f"Fin de intento de cancelación para reserva '{id_reserva}'.")
        return cancelada
    