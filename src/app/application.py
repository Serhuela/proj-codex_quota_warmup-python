"""Coordina la comprobación periódica de las cuotas de Codex."""

import os
import signal
from datetime import timedelta
from threading import Event
from types import FrameType

from business.quota_resetter import QuotaResetter
from config import DEFAULT_CONFIG_FILE
from services.codex.codex import Codex
from utils.configuration import Configuration, ConfigurationError
from utils.custom_logging import get_logger


logger = get_logger(__name__)


def _optional_text(value: object) -> str | None:
    """Normaliza un ajuste opcional de Codex.

    Args:
        value: Valor del fichero o del entorno.

    Returns:
        Texto sin espacios exteriores o None si está vacío.

    Raises:
        TypeError: Si el valor no es texto.
    """
    if not isinstance(value, str):
        raise TypeError("Se esperaba un valor de texto.")
    return value.strip() or None


def _load_config() -> tuple[int, int, str | None, str | None]:
    """Lee y valida la configuración de las comprobaciones de cuota.

    Returns:
        Intervalo y margen en segundos enteros, modelo y nivel de razonamiento.

    Raises:
        ConfigurationError: Si faltan parámetros o sus valores no son válidos.
        OSError: Si no se puede leer el fichero de configuración.
    """
    config = Configuration(os.environ.get("APP_CONFIG_FILE", DEFAULT_CONFIG_FILE))
    # Convertir desde texto evita aceptar booleanos o truncar decimales del YAML.
    interval = config.get("poll_interval_seconds", cast=lambda v: int(str(v)), required=True)
    detection_margin_seconds = config.get(
        "detection_margin_seconds", cast=lambda v: int(str(v)), required=True
    )
    if not 0 <= detection_margin_seconds < interval:
        raise ConfigurationError(
            "detection_margin_seconds debe ser mayor o igual que cero y menor que poll_interval_seconds."
        )
    model = config.get("model.name", cast=_optional_text)
    reasoning_effort = None
    if model:
        reasoning_effort = config.get("model.reasoning_effort", cast=_optional_text)
    return interval, detection_margin_seconds, model, reasoning_effort


def run() -> None:
    """Ejecuta el primer ciclo de inmediato y espera el intervalo configurado.

    SIGINT y SIGTERM detienen el demonio. Si una ejecución falla, registra el
    tipo de error sin incluir su texto, que podría contener datos sensibles, y
    vuelve a intentarlo en el siguiente ciclo.

    Raises:
        ConfigurationError: Si faltan parámetros o sus valores no son válidos.
        OSError: Si no se puede leer el fichero de configuración.
    """
    # Todos los ciclos comparten la configuración leída al arrancar.
    logger.debug("Cargando y validando la configuración de la aplicación.")
    interval, detection_margin_seconds, model, reasoning_effort = _load_config()
    detection_margin = timedelta(seconds=detection_margin_seconds)
    wait_label = f"{interval // 60} min" if interval % 60 == 0 else f"{interval} s"
    logger.info(
        f"Configuración cargada: intervalo entre comprobaciones: {wait_label}; "
        f"margen de detección: {detection_margin_seconds} s; "
        f"modelo: {model or 'predeterminado de Codex'}; "
        f"razonamiento: {reasoning_effort or 'predeterminado de Codex'}."
    )

    logger.debug("Preparando el cliente de Codex.")
    codex = Codex(model=model, reasoning_effort=reasoning_effort)
    quota_resetter = QuotaResetter(codex, detection_margin)
    stop_event = Event()

    def request_stop(signum: int, frame: FrameType | None) -> None:
        """Solicita una parada ordenada del ciclo periódico.

        Args:
            signum: Señal de terminación recibida.
            frame: Marco de ejecución interrumpido, o None.
        """
        stop_event.set()

    # Una señal interrumpe la espera o permite que termine el ciclo en curso.
    previous_sigint = signal.signal(signal.SIGINT, request_stop)
    previous_sigterm = signal.signal(signal.SIGTERM, request_stop)
    logger.info("Aplicación iniciada.")
    try:
        while not stop_event.is_set():
            logger.debug("Iniciando una nueva comprobación de cuotas.")
            try:
                quota_resetter.reset_quota()
            except RuntimeError as error:
                logger.error(f"No se pudo completar el ciclo de Codex: {error}")
            except Exception as error:
                logger.error(
                    f"Ejecución interrumpida por un error "
                    f"({type(error).__name__}); se reintentará."
                )
            # La espera empieza al terminar el ciclo, incluso si ha fallado.
            if not stop_event.is_set():
                logger.info(
                    f"En espera hasta el siguiente ciclo, dentro de {wait_label}."
                )
                stop_event.wait(interval)
    finally:
        logger.debug("Restaurando los manejadores de señales antes de salir.")
        signal.signal(signal.SIGINT, previous_sigint)
        signal.signal(signal.SIGTERM, previous_sigterm)
    logger.info("Aplicación detenida.")
