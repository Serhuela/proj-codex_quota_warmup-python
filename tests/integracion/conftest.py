"""Impide que un filtro amplio de pytest active envíos que consumen cuota."""

import pytest


def pytest_runtest_setup(item: pytest.Item) -> None:
    """Permite las pruebas con consumo de cuota solo al pedir su marca expresamente.

    Args:
        item: Prueba seleccionada por pytest.
    """
    if item.get_closest_marker("quota") and item.config.getoption("-m") != "quota":
        pytest.skip("El envío real requiere pytest -m quota.")
