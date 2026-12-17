"""Pruebas de integración de services/codex/codex.py con Codex real.

Comprueban la lectura de ambas ventanas y la respuesta a un mensaje.
El envío requiere -m quota y puede consumir cuota. No se comprueba
si el mensaje inicia una ventana nueva.
"""

from datetime import timedelta

import pytest

from services.codex.codex import Codex


@pytest.mark.integration
def test_get_windows() -> None:
    """Obtiene las ventanas de cinco horas y semanal de la cuenta de desarrollo."""
    snapshot = Codex().get_windows(detection_margin=timedelta(seconds=150))

    assert snapshot.five_hour_window is not None
    assert snapshot.weekly_window is not None
    assert snapshot.five_hour_window.duration_minutes == 300
    assert snapshot.weekly_window.duration_minutes == 10080

    for window in (snapshot.five_hour_window, snapshot.weekly_window):
        if window.used_percent is not None:
            assert 0 <= window.used_percent <= 100
        if window.resets_at is not None:
            assert window.resets_at.utcoffset() == timedelta(0)


@pytest.mark.quota
def test_send_message() -> None:
    """Solicita una respuesta breve con modelo y razonamiento configurados."""
    codex = Codex(model="gpt-6-luna", reasoning_effort="low")

    response = codex.send_message("Reply only OK.")

    assert response == "OK"
