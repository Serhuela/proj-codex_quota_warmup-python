# Codex Quota Warmup

[![Python 3.13+](https://img.shields.io/badge/Python-3.13%2B-3776AB)](pyproject.toml)
[![CI: pruebas unitarias](https://img.shields.io/badge/CI-pruebas_unitarias-44546A)](.github/workflows/unit-tests.yaml)
[![Docker: Linux ARM64](https://img.shields.io/badge/Docker-linux%2Farm64-086DD7)](ops/docker/Dockerfile)
[![Licencia MIT](https://img.shields.io/badge/Licencia-MIT-087F68)](LICENSE)

Codex Quota Warmup es un servicio en Python que supervisa **la ventana de cuota de cinco horas y la semanal de Codex**. Cuando detecta una ventana inactiva, envía un mensaje breve al modelo para iniciarla antes de la primera sesión de trabajo.

## ¿Qué ventaja tiene empezar antes?

Si empiezo a trabajar a las 11:00 y mi primera solicitud abre la ventana de cinco horas, la cuota se renueva a las 16:00. Con la ventana abierta desde las 08:00, la renovación llega a las 13:00, dos horas después de empezar a trabajar.

![La ventana de cinco horas va de 11:00 a 16:00 sin inicio anticipado y de 08:00 a 13:00 con él.](docs/window-timeline.svg)

El inicio anticipado adelanta la renovación sin aumentar el límite de cuota de la cuenta.

## Primeros pasos

### Preparar el entorno

Desde la raíz del repositorio, con Python 3.13 o superior y Bash:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e . --group dev
```

Para ejecutar las pruebas unitarias sin instalar Codex CLI ni iniciar sesión, usa `python -m pytest tests/unitarios`.

### Consultar la cuota

Sigue los pasos de [instalación de Codex CLI](ops/dev/preparacion_entorno.md) y habilita el [inicio de sesión por dispositivo](ops/autenticacion_codex.md). Antes de arrancar el servicio, puedes consultar ambas ventanas **sin enviar mensajes al modelo**:

```bash
export CODEX_HOME="$HOME/.local/share/codex-quota-warmup"
mkdir -p "$CODEX_HOME"
pytest -m integration -n 0 -s
```

Si Codex solicita autorización, sigue las instrucciones de la terminal. La sesión se guarda fuera del repositorio.

### Arrancar el servicio

En la misma terminal, ejecuta:

```bash
python -m app.main
```

El servicio comprueba la cuota al arrancar y espera diez minutos entre comprobaciones. **Puede enviar un mensaje desde la primera comprobación y consumir cuota.** Para detenerlo, pulsa `Ctrl+C`.

## Configuración

En [config.yaml](src/config/config.yaml) puedes ajustar el intervalo entre comprobaciones, el margen de detección, el modelo y el nivel de razonamiento. Para usar otro fichero, indica su ruta en `APP_CONFIG_FILE` antes de arrancar el servicio.

## Pruebas y despliegue

El [flujo de despliegue](.github/workflows/build-and-deploy.yaml) ejecuta las pruebas unitarias con cada cambio publicado en `main`. Si se superan, publica una imagen para Linux ARM64 y despliega el servicio con [Docker Compose](ops/docker/docker-compose.yml).

## Documentación del proyecto

[Código fuente](src/README_src.md) · [Pruebas](tests/README_tests.md) · [Automatización](.github/README_github.md) · [Operación y despliegue](ops/README_ops.md)

## Licencia

[MIT](LICENSE)
