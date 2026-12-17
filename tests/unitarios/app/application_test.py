"""Pruebas de configuración y recuperación de app/application.py.

Verifican los límites del margen de detección y la espera antes de reintentar
un ciclo fallido. No consultan Codex ni realizan esperas reales.
"""

from threading import Event
from unittest.mock import patch

import pytest

from app.application import _load_config, run
from utils.configuration import ConfigurationError


@pytest.mark.parametrize(
    ("interval", "margin", "is_valid"),
    [
        (90, -1, False),
        (90, 0, True),
        (90, 89, True),
        (90, 90, False),
        (90, 91, False),
    ],
)
def test_detection_margin_limits(interval: int, margin: int, is_valid: bool) -> None:
    """Acepta un margen desde cero hasta un segundo menos que el intervalo."""
    env = {
        "POLL_INTERVAL_SECONDS": str(interval),
        "DETECTION_MARGIN_SECONDS": str(margin),
    }

    with patch.dict("os.environ", env, clear=True):
        if is_valid:
            assert _load_config()[:2] == (interval, margin)
        else:
            with pytest.raises(ConfigurationError):
                _load_config()


def test_retries_failed_cycle_after_poll_interval() -> None:
    """Tras un fallo, espera el intervalo configurado antes de volver a comprobar."""
    env = {"POLL_INTERVAL_SECONDS": "90", "DETECTION_MARGIN_SECONDS": "15"}
    stop = Event()
    elapsed_seconds = 0
    attempt_times: list[int] = []

    def reset_quota() -> None:
        """Simula un fallo transitorio y solicita la parada al completar el reintento."""
        attempt_times.append(elapsed_seconds)
        if len(attempt_times) == 1:
            raise RuntimeError("Fallo temporal de Codex")
        stop.set()

    def wait(seconds: int) -> bool:
        """Avanza el tiempo simulado sin bloquear la prueba."""
        nonlocal elapsed_seconds
        elapsed_seconds += seconds
        return False

    with (
        patch.dict("os.environ", env, clear=True),
        patch("app.application.Codex"),
        patch("app.application.QuotaResetter.reset_quota", side_effect=reset_quota),
        patch("app.application.Event", return_value=stop),
        patch.object(stop, "wait", side_effect=wait),
    ):
        run()

    assert attempt_times == [0, 90]
