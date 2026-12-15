"""Pruebas de business/window.py.

Cubren el estado previo a la carga y los datos de consultas sucesivas.
No realizan consultas a Codex ni comprueban la presentación de las cuotas.
"""

from datetime import UTC, datetime, timedelta
from unittest import TestCase

from business.window import Window


class WindowTests(TestCase):
    """Comprueba el estado de la ventana en cada consulta."""

    def test_requires_data_before_evaluation(self):
        """Distingue una ventana sin consultar de una ya evaluada."""
        window = Window(300)
        self.assertIsNone(window.fetched_at)
        with self.assertRaises(RuntimeError):
            _ = window.is_possibly_uninitialized

    def test_refresh_replaces_previous_state(self):
        """Recalcula el tiempo restante y descarta datos ausentes al recargar."""
        window = Window(300)
        start = datetime(2026, 1, 1, tzinfo=UTC)
        reset = start + timedelta(hours=5)
        margin = timedelta(seconds=150)
        window.fill_data(
            fetched_at=start, used_percent=0, resets_at=reset, detection_margin=margin,
        )
        self.assertTrue(window.is_possibly_uninitialized)
        self.assertEqual(window.remaining, timedelta(hours=5))

        later = start + timedelta(minutes=10)
        window.fill_data(
            fetched_at=later, used_percent=0, resets_at=reset, detection_margin=margin,
        )
        self.assertEqual(window.fetched_at, later)
        self.assertEqual(window.remaining, timedelta(hours=4, minutes=50))
        self.assertFalse(window.is_possibly_uninitialized)

        window.fill_data(
            fetched_at=reset, used_percent=None, resets_at=None, detection_margin=margin,
        )
        self.assertIsNone(window.remaining)
        self.assertIsNone(window.resets_at)
        self.assertIsNone(window.used_percent)
        self.assertFalse(window.is_possibly_uninitialized)
