from abc import ABC, abstractmethod
from excepciones import ErrorValidacion, ErrorCalculoCosto


class Servicio(ABC):
    """Clase abstracta base para los servicios de Software FJ."""

    def __init__(
        self,
        id_servicio: str,
        nombre: str,
        tarifa_base: float,
        disponible: bool = True,
    ) -> None:
        if not isinstance(id_servicio, str) or not id_servicio.strip():
            raise ErrorValidacion("El ID del servicio no puede estar vacío.")
        if not isinstance(nombre, str) or len(nombre.strip()) < 3:
            raise ErrorValidacion("El nombre del servicio debe tener al menos 3 caracteres.")
        if not isinstance(tarifa_base, (int, float)) or tarifa_base <= 0:
            raise ErrorValidacion("La tarifa base del servicio debe ser mayor que cero.")
        if not isinstance(disponible, bool):
            raise ErrorValidacion("El estado de disponibilidad debe ser booleano (True/False).")

        self._id_servicio = id_servicio.strip()
        self._nombre = nombre.strip()
        self._tarifa_base = float(tarifa_base)
        self._disponible = disponible

    @property
    def id_servicio(self) -> str:
        return self._id_servicio

    @property
    def nombre(self) -> str:
        return self._nombre

    @property
    def tarifa_base(self) -> float:
        return self._tarifa_base

    @property
    def disponible(self) -> bool:
        return self._disponible

    @disponible.setter
    def disponible(self, estado: bool) -> None:
        if not isinstance(estado, bool):
            raise ErrorValidacion("La disponibilidad debe ser True o False.")
        self._disponible = estado

    def _calcular_total_con_ajustes(
        self, subtotal_base: float, descuento: float = 0.0, impuesto: float = 0.19
    ) -> float:
        """Aplica descuento (porcentaje entre 0 y 0.8) e impuesto (porcentaje >= 0)."""
        if subtotal_base < 0:
            raise ErrorCalculoCosto("El subtotal base no puede ser negativo.")
        if not isinstance(descuento, (int, float)) or not (0.0 <= descuento <= 0.8):
            raise ErrorCalculoCosto("El descuento debe estar entre 0.0 (0%) y 0.8 (80%).")
        if not isinstance(impuesto, (int, float)) or impuesto < 0.0 or impuesto > 1.0:
            raise ErrorCalculoCosto("El impuesto debe estar entre 0.0 (0%) y 1.0 (100%).")

        con_descuento = subtotal_base * (1 - float(descuento))
        total = con_descuento * (1 + float(impuesto))
        return round(total, 2)

    @abstractmethod
    def validar_parametros(self, cantidad: int) -> None:
        """Valida si la cantidad o duración es válida para este servicio."""
        pass

    @abstractmethod
    def describir(self) -> str:
        """Devuelve una descripción detallada del servicio."""
        pass

    @abstractmethod
    def calcular_costo(
        self, cantidad: int, descuento: float = 0.0, impuesto: float = 0.19
    ) -> float:
        """Calcula el costo final con parámetros opcionales de descuento e impuesto."""
        pass


class ReservaSala(Servicio):
    """Servicio especializado para reserva de salas (cantidad = horas)."""

    def __init__(
        self,
        id_servicio: str,
        nombre: str,
        tarifa_base: float,
        capacidad_personas: int,
        disponible: bool = True,
    ) -> None:
        super().__init__(id_servicio, nombre, tarifa_base, disponible)
        if not isinstance(capacidad_personas, int) or capacidad_personas <= 0:
            raise ErrorValidacion("La capacidad de la sala debe ser un número entero mayor a 0.")
        self.capacidad_personas = capacidad_personas

    def validar_parametros(self, cantidad: int) -> None:
        if not isinstance(cantidad, int) or isinstance(cantidad, bool) or cantidad <= 0:
            raise ErrorValidacion("La reserva de sala requiere un número entero de horas mayor a 0.")
        if cantidad > 12:
            raise ErrorValidacion("Una reserva de sala no puede superar las 12 horas continuas.")

    def describir(self) -> str:
        estado_txt = "Disponible" if self.disponible else "No disponible"
        return (
            f"[Sala] {self.nombre} (ID: {self.id_servicio}) - "
            f"Capacidad: {self.capacidad_personas} personas - "
            f"Tarifa/hora: ${self.tarifa_base:,.2f} - {estado_txt}"
        )

    def calcular_costo(
        self, cantidad: int, descuento: float = 0.0, impuesto: float = 0.19
    ) -> float:
        self.validar_parametros(cantidad)
        subtotal = self.tarifa_base * cantidad
        return self._calcular_total_con_ajustes(subtotal, descuento=descuento, impuesto=impuesto)


class AlquilerEquipo(Servicio):
    """Servicio especializado para alquiler de equipos (cantidad = días de alquiler)."""

    def __init__(
        self,
        id_servicio: str,
        nombre: str,
        tarifa_base: float,
        unidades_disponibles: int,
        disponible: bool = True,
    ) -> None:
        super().__init__(id_servicio, nombre, tarifa_base, disponible)
        if not isinstance(unidades_disponibles, int) or unidades_disponibles <= 0:
            raise ErrorValidacion("Las unidades disponibles deben ser un entero mayor a 0.")
        self.unidades_disponibles = unidades_disponibles

    def validar_parametros(self, cantidad: int) -> None:
        if not isinstance(cantidad, int) or isinstance(cantidad, bool) or cantidad <= 0:
            raise ErrorValidacion("El alquiler de equipo requiere un número entero de días mayor a 0.")
        if cantidad > 30:
            raise ErrorValidacion("El alquiler de equipo no puede superar los 30 días seguidos.")

    def describir(self) -> str:
        estado_txt = "Disponible" if self.disponible else "No disponible"
        return (
            f"[Equipo] {self.nombre} (ID: {self.id_servicio}) - "
            f"Unidades: {self.unidades_disponibles} - "
            f"Tarifa/día: ${self.tarifa_base:,.2f} - {estado_txt}"
        )

    def calcular_costo(
        self, cantidad: int, descuento: float = 0.0, impuesto: float = 0.19
    ) -> float:
        self.validar_parametros(cantidad)
        subtotal = self.tarifa_base * cantidad
        return self._calcular_total_con_ajustes(subtotal, descuento=descuento, impuesto=impuesto)


class AsesoriaEspecializada(Servicio):
    """Servicio especializado para asesorías técnicas/empresariales (cantidad = horas)."""

    def __init__(
        self,
        id_servicio: str,
        nombre: str,
        tarifa_base: float,
        especialidad: str,
        disponible: bool = True,
    ) -> None:
        super().__init__(id_servicio, nombre, tarifa_base, disponible)
        if not isinstance(especialidad, str) or len(especialidad.strip()) < 3:
            raise ErrorValidacion("La especialidad de la asesoría es obligatoria.")
        self.especialidad = especialidad.strip()

    def validar_parametros(self, cantidad: int) -> None:
        if not isinstance(cantidad, int) or isinstance(cantidad, bool) or cantidad <= 0:
            raise ErrorValidacion("La asesoría requiere un número entero de horas mayor a 0.")
        if cantidad > 40:
            raise ErrorValidacion("Una asesoría no puede superar las 40 horas por solicitud.")

    def describir(self) -> str:
        estado_txt = "Disponible" if self.disponible else "No disponible"
        return (
            f"[Asesoría] {self.nombre} ({self.especialidad}, ID: {self.id_servicio}) - "
            f"Tarifa/hora: ${self.tarifa_base:,.2f} - {estado_txt}"
        )

    def calcular_costo(
        self, cantidad: int, descuento: float = 0.0, impuesto: float = 0.19
    ) -> float:
        self.validar_parametros(cantidad)
        subtotal = self.tarifa_base * cantidad
        return self._calcular_total_con_ajustes(subtotal, descuento=descuento, impuesto=impuesto)