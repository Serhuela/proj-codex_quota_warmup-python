"""Autenticación, consulta de ventanas y solicitudes a Codex."""

import asyncio
import json
import logging
import subprocess
from datetime import UTC, datetime, timedelta

from business.window import Window
from business.window_snapshot import WindowSnapshot
from utils.custom_logging import get_logger


logger = get_logger(__name__)


class Codex:
    """Agrupa las operaciones de autenticación y uso de Codex."""

    def __init__(self, *, model: str | None = None, reasoning_effort: str | None = None) -> None:
        """Configura los envíos al modelo sin modificar las consultas de cuota.

        Args:
            model: Modelo para los mensajes o None para usar el predeterminado.
            reasoning_effort: Nivel opcional de razonamiento. Se ignora sin modelo.
        """
        self._model = model.strip() if model else None
        self._reasoning_effort = reasoning_effort

    def is_authenticated(self) -> bool:
        """Indica si Codex tiene una sesión de ChatGPT disponible.

        Consulta el estado mediante Codex CLI, que lee las credenciales del
        CODEX_HOME activo. No accede directamente al fichero de credenciales.

        Returns:
            True si Codex CLI informa de una sesión de ChatGPT; False si no hay
            sesión o si la autenticación activa es de otro tipo.

        Raises:
            RuntimeError: Si Codex CLI no está disponible o no puede determinar
                el estado de autenticación.
        """
        logger.debug("Consultando la sesión con codex login status.")
        try:
            result = subprocess.run(
                ["codex", "login", "status"],
                check=False,
                capture_output=True,
                text=True,
                timeout=30,
            )
        except subprocess.TimeoutExpired:
            logger.debug("Se agotó el tiempo de espera al consultar la sesión.")
            raise RuntimeError(
                "La consulta del estado de autenticación de Codex superó los 30 segundos."
            ) from None
        except FileNotFoundError:
            raise RuntimeError("No se encontró Codex CLI en PATH.") from None
        except OSError:
            raise RuntimeError("No se pudo ejecutar Codex CLI.") from None

        logger.debug(f"codex login status terminó con código {result.returncode}.")
        output = f"{result.stdout}\n{result.stderr}".casefold()
        if "logged in using chatgpt" in output:
            logger.debug("Estado de autenticación: sesión de ChatGPT activa.")
            return True
        if "not logged in" in output:
            logger.debug("Estado de autenticación: sin sesión.")
            return False
        if "api key configured" in output:
            logger.debug("Estado de autenticación: clave de API en lugar de sesión de ChatGPT.")
            return False

        logger.debug("Estado de autenticación desconocido. Se omite la salida del CLI.")
        raise RuntimeError(
            "Codex CLI no devolvió un estado de autenticación reconocible."
        )

    def authenticate(self) -> None:
        """Inicia el login por dispositivo y deja el flujo visible en la consola.

        Codex CLI escribe la URL y el código de un solo uso directamente en
        stdout. El método espera hasta que el login termina. Las credenciales
        se guardan bajo el CODEX_HOME heredado del proceso.

        Raises:
            RuntimeError: Si no se puede ejecutar Codex CLI o el login termina
                con error.
        """
        logger.debug("Iniciando codex login --device-auth y esperando la autorización.")
        try:
            result = subprocess.run(
                ["codex", "login", "--device-auth"],
                check=False,
            )
        except FileNotFoundError:
            raise RuntimeError("No se encontró Codex CLI en PATH.") from None
        except OSError:
            raise RuntimeError("No se pudo iniciar el login de Codex CLI.") from None

        logger.debug(f"El login por dispositivo terminó con código {result.returncode}.")
        if result.returncode != 0:
            raise RuntimeError(
                f"El login de Codex CLI terminó con código {result.returncode}."
            )

    def logout(self) -> None:
        """Cierra la sesión local de Codex y elimina sus credenciales guardadas."""
        ...

    def get_windows(self, detection_margin: timedelta) -> WindowSnapshot:
        """Consulta la cuota de Codex sin enviar mensajes al modelo.

        Args:
            detection_margin: Margen de detección que aplica cada ventana.

        Returns:
            Instantánea de ambas ventanas, con None para cada ventana ausente.

        Raises:
            RuntimeError: Si falla la comunicación o la respuesta no es válida.
        """
        logger.debug(f"Consultando cuotas sin enviar mensajes. Margen de detección: {detection_margin}.")
        try:
            result, started, received = asyncio.run(self._query_app_server("account/rateLimits/read"))
            return self._build_snapshot(result, started, received, detection_margin)
        except TimeoutError:
            raise RuntimeError("La consulta de cuota superó los 30 segundos.") from None
        except (OSError, ValueError, TypeError, OverflowError) as error:
            logger.debug(f"Error al procesar la consulta de cuota: {type(error).__name__}.")
            raise RuntimeError("No se pudo leer la cuota de Codex.") from None

    async def _query_app_server(self, method: str) -> tuple[dict, datetime, datetime]:
        """Realiza una consulta a App Server sin enviar mensajes al modelo.

        Args:
            method: Método de consulta de cuotas o de modelos disponibles.

        Returns:
            Respuesta e instantes de envío y recepción en UTC.

        Raises:
            TimeoutError: Si el servidor no responde a tiempo.
            RuntimeError: Si el servidor rechaza la consulta.
        """
        logger.debug(f"Abriendo codex app-server para {method}.")
        server = await asyncio.create_subprocess_exec(
            "codex", "app-server",
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
        )
        try:
            async with asyncio.timeout(30):
                client = {"name": "codex-quota-warmup", "version": "0.1.0"}
                initialize = {
                    "id": 1, "method": "initialize", "params": {"clientInfo": client}
                }
                logger.debug(f"Enviando a App Server: {json.dumps(initialize)}")
                server.stdin.write(f"{json.dumps(initialize)}\n".encode())
                await self._read_result(server.stdout, 1)
                logger.debug("Inicialización aceptada. Enviando la notificación initialized.")
                server.stdin.write(b'{"method":"initialized"}\n')

                request = {"id": 2, "method": method}
                if method == "model/list":
                    request["params"] = {}
                logger.debug(f"Enviando a App Server: {json.dumps(request)}")
                started = datetime.now(UTC)
                server.stdin.write(f"{json.dumps(request)}\n".encode())
                result = await self._read_result(server.stdout, 2)
                received = datetime.now(UTC)
                logger.debug(f"Respuesta de {method} recibida en {received - started}.")
                if logger.isEnabledFor(logging.DEBUG):
                    self._log_response(method, result)
                return result, started, received
        except TimeoutError:
            logger.debug(f"Tiempo de espera agotado en App Server al consultar {method}.")
            raise
        finally:
            logger.debug("Cerrando la entrada de App Server.")
            server.stdin.close()
            try:
                await asyncio.wait_for(server.wait(), timeout=2)
            except TimeoutError:
                logger.debug("App Server no terminó en dos segundos. Forzando el cierre.")
                server.kill()
                await server.wait()
            logger.debug("App Server cerrado.")

    @staticmethod
    def _log_response(method: str, result: dict) -> None:
        """Muestra solo campos de diagnóstico de respuestas conocidas.

        Args:
            method: Consulta realizada a App Server.
            result: Resultado sin filtrar, que puede contener datos privados.
        """
        if method == "account/rateLimits/read":
            limits = result.get("rateLimits")
            if not isinstance(limits, dict):
                logger.debug("Respuesta sin un objeto rateLimits válido.")
                return
            windows = {}
            for key in ("primary", "secondary"):
                if key not in limits:
                    continue
                data = limits[key]
                if not isinstance(data, dict):
                    windows[key] = None
                    continue
                windows[key] = {
                    field: data[field]
                    for field in ("windowDurationMins", "usedPercent", "resetsAt")
                    if field in data and type(data[field]) in (int, float, type(None))
                }
            summary = {"rateLimits": windows}
            logger.debug(f"Respuesta filtrada de {method}: {json.dumps(summary)}")
        elif method == "model/list":
            models = result.get("data")
            if not isinstance(models, list):
                logger.debug("Respuesta del catálogo sin una lista de modelos válida.")
                return
            logger.debug(f"Respuesta de {method}: {len(models)} modelos.")
            for model in models:
                if not isinstance(model, dict):
                    continue
                summary = {
                    key: model[key] for key in ("model", "isDefault", "defaultReasoningEffort")
                    if isinstance(model.get(key), (str, bool))
                }
                levels = model.get("supportedReasoningEfforts")
                if isinstance(levels, list):
                    summary["supportedReasoningEfforts"] = [
                        level["reasoningEffort"] for level in levels
                        if isinstance(level, dict) and isinstance(level.get("reasoningEffort"), str)
                    ]
                logger.debug(f"Modelo de {method}: {json.dumps(summary)}")

    @staticmethod
    def _build_snapshot(
        result: dict, started: datetime, received: datetime, detection_margin: timedelta
    ) -> WindowSnapshot:
        """Convierte los límites de Codex en ventanas evaluadas.

        Args:
            result: Resultado de la consulta de cuota.
            started: Instante de envío.
            received: Instante de recepción.
            detection_margin: Margen de detección común a ambas ventanas.

        Returns:
            Instantánea de las ventanas disponibles.

        Raises:
            RuntimeError: Si la respuesta no incluye los límites de la cuenta.
        """
        limits = result.get("rateLimits")
        if not isinstance(limits, dict):
            raise RuntimeError("Codex no devolvió los límites de la cuenta.")
        # La duración identifica cada ventana aunque cambie el orden de la respuesta.
        windows: dict[int, Window] = {}
        for key in ("primary", "secondary"):
            data = limits.get(key)
            if not isinstance(data, dict):
                logger.debug(f"rateLimits.{key}: no hay datos de ventana.")
                continue
            minutes = data.get("windowDurationMins")
            if type(minutes) is not int or minutes not in (300, 10080):
                logger.debug(f"rateLimits.{key}: duración ausente o distinta de cinco horas y siete días.")
                continue
            timestamp = data.get("resetsAt")
            reset = None
            if timestamp is not None:
                reset = datetime.fromtimestamp(timestamp, UTC)
            window = Window(minutes)
            window.fill_data(
                fetched_at=received,
                used_percent=data.get("usedPercent"),
                resets_at=reset,
                detection_margin=detection_margin,
            )
            windows[minutes] = window
            logger.debug(
                f"rateLimits.{key} → ventana de {minutes} min: consulta={received}, "
                f"reinicio={reset}, tiempo restante={window.remaining}, "
                f"posiblemente sin inicializar={window.is_possibly_uninitialized}."
            )

        return WindowSnapshot(
            five_hour_window=windows.get(300),
            weekly_window=windows.get(10080),
            request_started_at=started,
            response_received_at=received,
        )

    @staticmethod
    async def _read_result(stream: asyncio.StreamReader, request_id: int) -> dict:
        """Lee la respuesta solicitada e ignora notificaciones intercaladas.

        Args:
            stream: Salida del servidor.
            request_id: Identificador de la petición pendiente.

        Returns:
            Resultado de la petición.

        Raises:
            RuntimeError: Si el servidor devuelve un error o cierra la salida.
        """
        logger.debug(f"Esperando respuesta de App Server con id={request_id}.")
        while line := await stream.readline():
            message = json.loads(line)
            if not isinstance(message, dict) or message.get("id") != request_id:
                logger.debug(f"Se omite un mensaje intercalado mientras se espera id={request_id}.")
                continue
            result = message.get("result")
            if isinstance(result, dict):
                logger.debug(f"Respuesta recibida: id={request_id}, tamaño={len(line)} bytes.")
                return result
            error = message.get("error")
            code = error.get("code") if isinstance(error, dict) else None
            logger.debug(f"Error de App Server: id={request_id}, código={code if type(code) is int else 'desconocido'}.")
            raise RuntimeError("Codex rechazó la petición a App Server.")
        logger.debug(f"App Server cerró la salida sin responder a id={request_id}.")
        raise RuntimeError("Codex cerró la conexión sin responder.")

    def _model_options(self) -> list[str]:
        """Valida el modelo y su razonamiento antes de consumir cuota.

        Returns:
            Argumentos para Codex CLI o una lista vacía para usar sus valores
            predeterminados si falta el modelo o no se puede validar la selección.
        """
        if not self._model:
            logger.debug("Sin modelo configurado. Codex elegirá el modelo y el razonamiento.")
            return []

        logger.debug("Consultando el catálogo para validar el modelo y el razonamiento.")
        try:
            catalog, _, _ = asyncio.run(self._query_app_server("model/list"))
        except (OSError, RuntimeError, ValueError) as error:
            logger.debug(f"Fallo al consultar model/list: {type(error).__name__}.")
            logger.warning("No se pudo consultar el catálogo. Se usarán los valores predeterminados de Codex.")
            return []

        models = catalog.get("data")
        if isinstance(models, list):
            for model in models:
                if not isinstance(model, dict) or model.get("model") != self._model:
                    continue
                options = ["--model", self._model]
                if not self._reasoning_effort:
                    logger.debug(f"Modelo disponible: {self._model}. Se usará su razonamiento predeterminado.")
                    return options
                levels = model.get("supportedReasoningEfforts")
                if isinstance(levels, list) and any(
                    isinstance(level, dict) and level.get("reasoningEffort") == self._reasoning_effort
                    for level in levels
                ):
                    logger.debug(f"Selección validada: modelo={self._model}, razonamiento={self._reasoning_effort}.")
                    return options + ["--config", f'model_reasoning_effort="{self._reasoning_effort}"']
                logger.debug("El modelo está disponible, pero no anuncia el razonamiento solicitado.")
                break
            else:
                logger.debug("El modelo configurado no figura en el catálogo.")

        logger.warning(
            "El catálogo no confirma el modelo o el razonamiento configurado. "
            "Se usarán los valores predeterminados de Codex."
        )
        return []

    def send_message(self, message: str) -> str:
        """Envía una solicitud efímera al modelo que puede consumir cuota.

        Args:
            message: Texto de la solicitud.

        Returns:
            Respuesta del modelo.

        Raises:
            RuntimeError: Si falla la ejecución de Codex CLI.
        """
        command = [
            "codex", "exec", "--ephemeral", "--skip-git-repo-check",
            "--sandbox", "read-only",
        ]
        command.extend(self._model_options())
        command.extend(["--", message])

        logger.debug(f"Ejecutando codex exec en modo efímero de solo lectura. Mensaje de {len(message)} caracteres.")
        try:
            result = subprocess.run(
                command,
                stdin=subprocess.DEVNULL,
                capture_output=True,
                text=True,
                timeout=30,
                check=False,
            )
        except subprocess.TimeoutExpired:
            logger.debug("Se agotó el tiempo de espera de codex exec.")
            raise RuntimeError("El envío a Codex superó los 30 segundos.") from None
        except OSError:
            raise RuntimeError("No se pudo ejecutar Codex CLI.") from None
        logger.debug(f"codex exec terminó con código {result.returncode}.")
        if result.returncode != 0:
            raise RuntimeError(f"El envío a Codex terminó con código {result.returncode}.")
        response = result.stdout.strip()
        if response == "OK":
            logger.debug("Respuesta del modelo: OK")
        else:
            logger.debug(f"Respuesta del modelo: {len(response)} caracteres. Se omite el texto libre.")
        return response
