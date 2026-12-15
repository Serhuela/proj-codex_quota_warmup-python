"""Configuración compartida de los logs del proceso y de cada módulo."""

import logging
import os
import sys


logging.basicConfig(
    level=logging.INFO,
    format=(
        "%(asctime)s - %(levelname)s - "
        "[%(name)s:%(lineno)d - %(funcName)s()] - %(message)s"
    ),
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[logging.StreamHandler(sys.stdout)],
    force=True,
)


def get_logger(name: str) -> logging.Logger:
    """Devuelve el logger identificado por el nombre del módulo.

    Args:
        name: Nombre del módulo que emite los mensajes; normalmente __name__.

    Returns:
        Logger con el nivel indicado por LOG_LEVEL (DEBUG o INFO). Por defecto,
        usa DEBUG en desarrollo e INFO en los demás entornos.
    """
    logger = logging.getLogger(name)
    development = os.getenv("APP_ENV", "development") == "development"
    default_level = "DEBUG" if development else "INFO"
    level = os.getenv("LOG_LEVEL", default_level).strip().upper()
    logger.setLevel(logging.DEBUG if level == "DEBUG" else logging.INFO)
    return logger
