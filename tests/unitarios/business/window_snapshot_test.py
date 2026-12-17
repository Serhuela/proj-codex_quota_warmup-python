"""Pruebas de selección de candidatas en business/window_snapshot.py.

Cubre la selección y el orden de las ventanas sin consultar Codex ni verificar
la regla que determina si cada ventana es candidata.
"""

from datetime import UTC, datetime, timedelta

import pytest

from business.window import Window
from business.window_snapshot import WindowSnapshot


def _window(duration_minutes: int, is_candidate: bool, now: datetime) -> Window:
    """Crea una ventana con el resultado de elegibilidad solicitado."""
    window = Window(duration_minutes)
    window.fill_data(
        fetched_at=now,
        used_percent=0 if is_candidate else 1,
        resets_at=(
            now + timedelta(minutes=duration_minutes) if is_candidate else now
        ),
        detection_margin=timedelta(seconds=150),
    )
    return window


@pytest.mark.parametrize(
    ("five_hour_candidate", "weekly_candidate", "expected_names"),
    [
        (None, None, ()),
        (False, False, ()),
        (True, None, ("five_hour",)),
        (None, True, ("weekly",)),
        (True, True, ("five_hour", "weekly")),
    ],
    ids=(
        "no-windows",
        "no-candidates",
        "five-hour-only",
        "weekly-only",
        "both-candidates",
    ),
)
def test_returns_existing_candidate_windows_in_five_hour_then_weekly_order(
    five_hour_candidate: bool | None,
    weekly_candidate: bool | None,
    expected_names: tuple[str, ...],
) -> None:
    """Filtra las ausentes y no candidatas, conservando el orden estable."""
    now = datetime(2026, 1, 1, tzinfo=UTC)
    five_hour = (
        _window(300, five_hour_candidate, now)
        if five_hour_candidate is not None
        else None
    )
    weekly = (
        _window(10080, weekly_candidate, now)
        if weekly_candidate is not None
        else None
    )
    snapshot = WindowSnapshot(
        five_hour_window=five_hour,
        weekly_window=weekly,
        request_started_at=now - timedelta(seconds=2),
        response_received_at=now,
    )
    windows_by_name = {
        "five_hour": five_hour,
        "weekly": weekly,
    }
    expected = tuple(windows_by_name[key] for key in expected_names)

    assert snapshot.initialization_candidates() == expected
