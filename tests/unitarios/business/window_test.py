"""Pruebas de la regla que identifica ventanas posiblemente sin inicializar.

Cubre el límite inferior del margen de detección, el aviso por excesos y los
datos que descartan una ventana. No prueba consultas a Codex ni selección conjunta.
"""

import logging
from datetime import UTC, datetime, timedelta

import pytest

from business.window import Window


@pytest.mark.parametrize(
    (
        "duration_minutes",
        "used_percent",
        "remaining",
        "detection_margin_seconds",
        "expected_uninitialized",
    ),
    [
        (300, 1, timedelta(hours=5), 150, False),
        (300, 0, timedelta(0), 150, False),
        (300, 0, timedelta(hours=5), 150, True),
        (300, 0, timedelta(hours=4, minutes=57, seconds=30), 150, True),
        (300, 0, timedelta(hours=4, minutes=57, seconds=30, microseconds=1), 150, True),
        (300, 0, timedelta(hours=4, minutes=57, seconds=29), 150, False),
        (300, 0, timedelta(hours=4, minutes=57, seconds=29, microseconds=999999), 150, False),
        (300, 0, timedelta(hours=5, seconds=150), 150, True),
        (300, 0, timedelta(hours=5, seconds=151), 150, True),
        (300, 0, timedelta(hours=10), 150, True),
        (300, 0, timedelta(hours=5), 0, True),
        (300, 0, timedelta(hours=4, minutes=59, seconds=59), 0, False),
        (300, 0, timedelta(seconds=-1), 150, False),
        (10080, 0, timedelta(days=7), 150, True),
        (10080, 0, timedelta(days=7, seconds=-150), 150, True),
        (10080, 0, timedelta(days=7, seconds=-151), 150, False),
        (10080, 0, timedelta(days=7, seconds=150), 150, True),
        (10080, 0, timedelta(days=7, seconds=151), 150, True),
        (60, 0, timedelta(minutes=30), 1800, True),
        (60, 0, timedelta(minutes=29, seconds=59), 1800, False),
        (60, 0, timedelta(minutes=30), 3600, True),
        (60, 0, timedelta(minutes=29, seconds=59), 3600, False),
        (300, None, timedelta(hours=5), 150, True),
        (300, None, timedelta(hours=4), 150, False),
        (300, 0, None, 150, True),
        (300, None, None, 150, True),
        (60, 0, timedelta(minutes=10), 3600, False),
    ],
)
def test_initialization_rule_returns_expected_result(
    duration_minutes: int,
    used_percent: int | None,
    remaining: timedelta | None,
    detection_margin_seconds: int,
    expected_uninitialized: bool,
) -> None:
    """Evalúa resultados positivos y negativos de la regla de inicialización."""
    fetched_at = datetime(2026, 1, 1, tzinfo=UTC)
    resets_at = fetched_at + remaining if remaining is not None else None
    window = Window(duration_minutes)

    window.fill_data(
        fetched_at=fetched_at,
        used_percent=used_percent,
        resets_at=resets_at,
        detection_margin=timedelta(seconds=detection_margin_seconds),
    )

    assert window.is_possibly_uninitialized is expected_uninitialized


@pytest.mark.parametrize("duration_minutes", [300, 10080])
def test_warns_when_remaining_exceeds_duration_and_margin(
    duration_minutes: int, caplog: pytest.LogCaptureFixture
) -> None:
    """Avisa del exceso sin descartar la ventana como candidata."""
    fetched_at = datetime(2026, 1, 1, tzinfo=UTC)
    remaining = timedelta(minutes=duration_minutes, seconds=151)
    window = Window(duration_minutes)
    caplog.set_level(logging.WARNING, logger="business.window")

    window.fill_data(
        fetched_at=fetched_at,
        used_percent=0,
        resets_at=fetched_at + remaining,
        detection_margin=timedelta(seconds=150),
    )

    assert window.is_possibly_uninitialized
    assert len(caplog.records) == 1
    assert caplog.records[0].levelno == logging.WARNING
    assert caplog.records[0].name == "business.window"
