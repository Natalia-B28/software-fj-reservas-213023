import logging
import os


def crear_logger(nombre_archivo: str = "registro_software_fj.log") -> logging.Logger:
    """Crea y devuelve un logger que guarda eventos y errores en un archivo de texto."""
    logger = logging.getLogger("SoftwareFJLogger")
    logger.setLevel(logging.INFO)

    # Evita que se dupliquen los mensajes si se llama más de una vez
    if not logger.handlers:
        ruta_log = os.path.join(os.path.dirname(os.path.abspath(__file__)), nombre_archivo)
        manejador_archivo = logging.FileHandler(ruta_log, mode="a", encoding="utf-8")
        formato = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")
        manejador_archivo.setFormatter(formato)
        logger.addHandler(manejador_archivo)

    return logger