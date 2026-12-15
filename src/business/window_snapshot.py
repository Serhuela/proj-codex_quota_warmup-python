"""Agrupa las ventanas obtenidas en una única consulta de cuota."""

from dataclasses import dataclass
from datetime import datetime

from business.window import Window


@dataclass(frozen=True)
class WindowSnapshot:
    """Ventanas y marcas de tiempo de una consulta a Codex."""

    five_hour_window: Window | None
    weekly_window: Window | None
    request_started_at: datetime
    response_received_at: datetime

    def initialization_candidates(self) -> tuple[Window, ...]:
        """Selecciona las ventanas que podrían necesitar inicialización.

        Returns:
            Las candidatas evaluadas en el mismo instante.
        """
        return tuple(
            window for window in (self.five_hour_window, self.weekly_window)
            if window is not None and window.is_possibly_uninitialized
        )
