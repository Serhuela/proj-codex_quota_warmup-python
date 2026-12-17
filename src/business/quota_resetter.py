"""Coordina la comprobación e inicialización de las ventanas de cuota."""

from datetime import timedelta

from services.codex.codex import Codex
from utils.custom_logging import get_logger

logger = get_logger(__name__)


class QuotaResetter:
    """Ejecuta un ciclo de comprobación de las dos ventanas de Codex."""

    def __init__(self, codex: Codex, detection_margin: timedelta) -> None:
        """Prepara las dependencias comunes a todos los ciclos.

        Args:
            codex: Cliente que gestiona la sesión y las solicitudes.
            detection_margin: Margen para detectar ventanas sin inicializar.
        """
        self._codex = codex
        self._detection_margin = detection_margin

    def reset_quota(self) -> None:
        """Envía un único mensaje si alguna ventana es candidata.

        El mensaje puede consumir cuota. El ciclo no verifica posteriormente si
        Codex cambió las fechas de reinicio.

        Raises:
            RuntimeError: Si Codex no puede consultar las ventanas o enviar el mensaje.
        """
        logger.info(":::::::::: PASO 1: comprobar ventanas candidatas ::::::::::")
        snapshot = self._codex.get_windows(self._detection_margin)
        if not snapshot.initialization_candidates():
            return

        logger.info(":::::::::: PASO 2: solicitar inicialización ::::::::::")
        self._codex.send_message("Reply only OK.")
