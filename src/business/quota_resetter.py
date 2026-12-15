"""Coordina la comprobación e inicialización de las ventanas de cuota."""

from datetime import timedelta

from business.window import Window
from services.codex.codex import Codex
from utils.custom_logging import get_logger

logger = get_logger(__name__)


def _format_window(window: Window | None) -> str:
    """Describe la cuota y el reinicio en la zona horaria del proceso.

    Args:
        window: Ventana devuelta por Codex, si existe.

    Returns:
        Resumen con los datos disponibles y el tiempo restante sin negativos.
    """
    if window is None:
        return "sin datos de Codex"

    available = "desconocido"
    if window.used_percent is not None:
        available = f"{max(0, 100 - window.used_percent)} %"
    if window.resets_at is None or window.remaining is None:
        return f"disponible: {available} | reinicio: desconocido"

    reset = window.resets_at.astimezone()
    seconds = int(window.remaining.total_seconds())
    days, seconds = divmod(seconds, 86400)
    hours, seconds = divmod(seconds, 3600)
    minutes, seconds = divmod(seconds, 60)
    remaining = f"{hours:02}h_{minutes:02}m_{seconds:02}s"
    if days:
        remaining = f"{days}d__{remaining}"
    return (
        f"disponible: {available} | reinicio: {reset:%Y-%m-%d %H:%M:%S %Z} "
        f"| tiempo restante: {remaining}"
    )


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
        """Comprueba la sesión y trata de iniciar las ventanas candidatas.

        Envía como máximo un mensaje, que puede consumir cuota. No restablece
        el saldo consumido ni fuerza un reinicio en Codex.

        Raises:
            RuntimeError: Si falla la autenticación, la consulta o el envío.
        """
        self._ensure_authenticated()
        logger.debug("Consultando las ventanas de cinco horas y semanal.")
        before = self._codex.get_windows(self._detection_margin)
        candidates = before.initialization_candidates()
        for label, window in (("5 horas", before.five_hour_window), ("7 días", before.weekly_window)):
            summary = _format_window(window)
            if window in candidates:
                summary += " | posiblemente sin inicializar"
            logger.info(f"Ventana de {label} | {summary}")

        if not candidates:
            logger.debug("No hay ventanas candidatas. Ciclo completado sin envío.")
            return

        # Un solo mensaje puede iniciar ambas ventanas.
        logger.info("Enviando un mensaje mínimo a Codex para iniciar las ventanas candidatas.")
        self._codex.send_message("Reply only OK.")

        # La respuesta del modelo por sí sola no confirma la inicialización.
        logger.debug("Comprobando las fechas de reinicio tras el envío.")
        after = self._codex.get_windows(self._detection_margin)
        for previous, current in (
            (before.five_hour_window, after.five_hour_window),
            (before.weekly_window, after.weekly_window),
        ):
            if previous is None or previous not in candidates:
                continue
            reset = current.resets_at if current else None
            label = f"Ventana de {previous.duration_minutes} min"
            if reset is None or reset == previous.resets_at:
                logger.warning(f"{label} | inicialización sin confirmar tras el envío.")
            else:
                logger.info(f"{label} | el reinicio cambió de {previous.resets_at} a {reset}.")

    def _ensure_authenticated(self) -> None:
        """Reutiliza la sesión o inicia y verifica el login por dispositivo.

        Raises:
            RuntimeError: Si no se consigue una sesión válida de ChatGPT.
        """
        logger.debug("Comprobando si Codex tiene una sesión de ChatGPT activa.")
        if self._codex.is_authenticated():
            logger.debug("Sesión activa. Se reutiliza sin volver a iniciar sesión.")
            return

        logger.info(
            "No hay una sesión de ChatGPT autenticada en CODEX_HOME. "
            "Iniciando login por dispositivo; sigue la URL y el código que imprime Codex."
        )
        self._codex.authenticate()
        logger.debug("Login por dispositivo terminado. Verificando la nueva sesión.")
        if not self._codex.is_authenticated():
            raise RuntimeError("El login terminó sin una sesión de ChatGPT válida.")
        logger.info("Nueva sesión de ChatGPT verificada.")
