from abc import ABC, abstractmethod
from excepciones import ErrorValidacion


class EntidadBase(ABC):
    """Clase abstracta base para entidades generales del sistema."""

    def __init__(self, id_entidad: str) -> None:
        # Valida que el identificador no esté vacío
        if not isinstance(id_entidad, str) or not id_entidad.strip():
            raise ErrorValidacion("El ID de la entidad no puede estar vacío.")
        self._id_entidad = id_entidad.strip()

    @property
    def id_entidad(self) -> str:
        """Devuelve el ID de la entidad."""
        return self._id_entidad

    @abstractmethod
    def resumen(self) -> str:
        """Método abstracto que cada entidad debe implementar."""
        pass


class Cliente(EntidadBase):
    """Representa un cliente con datos encapsulados y validaciones."""

    def __init__(self, id_entidad: str, nombre: str, correo: str, documento: str) -> None:
        # Llama al constructor de la clase padre (EntidadBase)
        super().__init__(id_entidad)
        # Usa los setters para que se validen los datos desde el inicio
        self.nombre = nombre
        self.correo = correo
        self.documento = documento

    @property
    def nombre(self) -> str:
        return self._nombre

    @nombre.setter
    def nombre(self, valor: str) -> None:
        if not isinstance(valor, str) or len(valor.strip()) < 2:
            raise ErrorValidacion("El nombre del cliente debe tener al menos 2 caracteres.")
        self._nombre = valor.strip()

    @property
    def correo(self) -> str:
        return self._correo

    @correo.setter
    def correo(self, valor: str) -> None:
        if not isinstance(valor, str) or "@" not in valor or "." not in valor.split("@")[-1]:
            raise ErrorValidacion(f"Correo electrónico inválido: '{valor}'.")
        self._correo = valor.strip().lower()

    @property
    def documento(self) -> str:
        return self._documento

    @documento.setter
    def documento(self, valor: str) -> None:
        if not isinstance(valor, str) or len(valor.strip()) < 5:
            raise ErrorValidacion("El documento del cliente debe tener al menos 5 caracteres.")
        self._documento = valor.strip()

    def resumen(self) -> str:
        """Devuelve un resumen legible del cliente."""
        return (
            f"Cliente [{self.id_entidad}]: {self.nombre} | "
            f"Doc: {self.documento} | Correo: {self.correo}"
        )