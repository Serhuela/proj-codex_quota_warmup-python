"""Representa una ventana de cuota de Codex."""

from datetime import datetime, timedelta

from utils.custom_logging import get_logger


logger = get_logger(__name__)


class Window:
    """Ventana definida por su duración y los datos de una consulta."""

    def __init__(self, duration_minutes: int) -> None:
        """Define la ventana sin consultar Codex.

        Args:
            duration_minutes: Duración total de la ventana en minutos.
        """
        self._duration_minutes = duration_minutes
        self._fetched_at: datetime | None = None
        self._used_percent: int | None = None
        self._resets_at: datetime | None = None
        self._remaining: timedelta | None = None
        self._possibly_uninitialized: bool | None = None

    def fill_data(
        self,
        *,
        fetched_at: datetime,
        used_percent: int | None,
        resets_at: datetime | None,
        detection_margin: timedelta,
    ) -> None:
        """Guarda los datos y evalúa la ventana en el instante de la consulta.

        Args:
            fetched_at: Instante de recepción de la respuesta de Codex.
            used_percent: Porcentaje consumido o None si se desconoce.
            resets_at: Fecha del siguiente reinicio o None si se desconoce.
            detection_margin: Margen mínimo tolerado por debajo de la duración.
        """
        remaining = None
        if resets_at is not None:
            remaining = max(timedelta(0), resets_at - fetched_at)

        duration = timedelta(minutes=self.duration_minutes)
        maximum_detection_margin = duration / 2
        effective_detection_margin = detection_margin
        if detection_margin > maximum_detection_margin:
            effective_detection_margin = maximum_detection_margin
            logger.warning(
                f"El margen de detección ({detection_margin}) supera la mitad de "
                f"la ventana ({maximum_detection_margin}); se limita a este máximo."
            )

        if (
            remaining is not None
            and remaining > duration + effective_detection_margin
        ):
            logger.warning(
                f"El tiempo restante de la ventana ({remaining}) supera "
                f"su duración ({duration})."
            )

        self._possibly_uninitialized = (
            used_percent in (None, 0)
            and (
                remaining is None
                or (
                    remaining > timedelta(0)
                    and remaining >= duration - effective_detection_margin
                )
            )
        )
        self._fetched_at = fetched_at
        self._used_percent = used_percent
        self._resets_at = resets_at
        self._remaining = remaining

    @property
    def duration_minutes(self) -> int:
        """Duración total que identifica el tipo de ventana."""
        return self._duration_minutes

    @property
    def fetched_at(self) -> datetime | None:
        """Instante de la última consulta o None antes de cargar datos."""
        return self._fetched_at

    @property
    def used_percent(self) -> int | None:
        """Porcentaje consumido comunicado por Codex, si se conoce."""
        return self._used_percent

    @property
    def resets_at(self) -> datetime | None:
        """Fecha de reinicio comunicada por Codex, si se conoce."""
        return self._resets_at

    @property
    def remaining(self) -> timedelta | None:
        """Tiempo restante al recibir la respuesta, no una cuenta atrás en vivo."""
        return self._remaining

    @property
    def is_possibly_uninitialized(self) -> bool:
        """Indica si la consulta sugiere que la ventana está sin inicializar.

        Returns:
            False si faltan datos o no se cumple la regla. Una ventana recién
            iniciada con consumo redondeado a cero también puede dar True.

        Raises:
            RuntimeError: Si todavía no se han cargado datos.
        """
        if self._possibly_uninitialized is None:
            raise RuntimeError("Debes llamar a fill_data() antes de evaluar la ventana.")
        return self._possibly_uninitialized
