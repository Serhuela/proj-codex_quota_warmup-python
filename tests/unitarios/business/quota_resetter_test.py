"""Pruebas del envío condicional en business/quota_resetter.py.

Verifica la relación entre el estado de las ventanas y el envío, sin
consultar el servicio real ni comprobar el contenido de los logs.
"""

from datetime import UTC, datetime, timedelta
from unittest.mock import Mock

import pytest

from business.quota_resetter import QuotaResetter
from business.window import Window
from business.window_snapshot import WindowSnapshot
from services.codex.codex import Codex


DETECTION_MARGIN = timedelta(seconds=150)
FETCHED_AT = datetime(2026, 1, 1, tzinfo=UTC)


@pytest.mark.parametrize(
    ("five_hour_initialized", "weekly_initialized"),
    [
        (False, False),
        (False, True),
        (True, False),
        (True, True),
    ],
    ids=(
        "both-uninitialized",
        "five-hour-uninitialized",
        "weekly-uninitialized",
        "both-initialized",
    ),
)
def test_sends_message_when_any_window_is_uninitialized(
    five_hour_initialized: bool,
    weekly_initialized: bool,
) -> None:
    """Envía un único mensaje si alguna ventana está sin inicializar."""
    five_hour_window = Window(300)
    five_hour_window.fill_data(
        fetched_at=FETCHED_AT,
        used_percent=1 if five_hour_initialized else 0,
        resets_at=FETCHED_AT + timedelta(minutes=300),
        detection_margin=DETECTION_MARGIN,
    )
    weekly_window = Window(10080)
    weekly_window.fill_data(
        fetched_at=FETCHED_AT,
        used_percent=1 if weekly_initialized else 0,
        resets_at=FETCHED_AT + timedelta(minutes=10080),
        detection_margin=DETECTION_MARGIN,
    )
    snapshot = WindowSnapshot(
        five_hour_window=five_hour_window,
        weekly_window=weekly_window,
        request_started_at=FETCHED_AT,
        response_received_at=FETCHED_AT,
    )
    codex = Mock(spec=Codex)
    codex.get_windows.return_value = snapshot
    resetter = QuotaResetter(codex, DETECTION_MARGIN)

    resetter.reset_quota()

    if five_hour_initialized and weekly_initialized:
        codex.send_message.assert_not_called()
    else:
        codex.send_message.assert_called_once_with("Reply only OK.")
