class ErrorSistemaSoftwareFJ(Exception):
    """Error base para todo lo que pase en el sistema de Software FJ."""
    pass


class ErrorValidacion(ErrorSistemaSoftwareFJ):
    """Se lanza cuando un dato es inválido (correo mal escrito, nombre vacío, etc.)."""
    pass


class ErrorServicioNoDisponible(ErrorSistemaSoftwareFJ):
    """Se lanza cuando intentan reservar un servicio que no está disponible."""
    pass


class ErrorOperacionReserva(ErrorSistemaSoftwareFJ):
    """Se lanza cuando se intenta hacer algo no permitido con una reserva."""
    pass
class ErrorCalculoCosto(ErrorSistemaSoftwareFJ):
    """Se lanza cuando hay un cálculo inconsistente o valores fuera de rango."""
    pass