# Codex Quota Warmup

[![Python 3.13+](https://img.shields.io/badge/Python-3.13%2B-3776AB)](pyproject.toml)
[![CI: unit tests](https://img.shields.io/badge/CI-unit_tests-44546A)](.github/workflows/unit-tests.yaml)
[![Docker: Linux ARM64](https://img.shields.io/badge/Docker-linux%2Farm64-086DD7)](ops/docker/Dockerfile)
[![License: MIT](https://img.shields.io/badge/License-MIT-087F68)](LICENSE)

Codex Quota Warmup is a Python service that monitors **Codex’s five-hour and weekly quota windows**. When it detects an inactive window, it sends a short prompt to the model to start the window before your first work session.

## Why start the window early?

If I start work at 11:00 and my first request opens the five-hour window, my quota resets at 16:00. If the window opens at 08:00, my quota resets at 13:00, just two hours into my workday.

![The five-hour window runs from 11:00 to 16:00 without a warmup and from 08:00 to 13:00 with one.](docs/window-timeline.svg)

Starting the window early brings the reset forward without increasing the account’s quota limit.

## Getting started

### Set up the environment

From the repository root, run these commands in Bash with Python 3.13 or later:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e . --group dev
```

To run the unit tests without installing Codex CLI or signing in, use `python -m pytest tests/unitarios`.

### Check your quota

Follow the [Codex CLI installation instructions](ops/dev/preparacion_entorno.md) and enable [device sign-in](ops/autenticacion_codex.md). Before starting the service, you can check both windows **without sending a prompt to the model**:

```bash
export CODEX_HOME="$HOME/.local/share/codex-quota-warmup"
mkdir -p "$CODEX_HOME"
pytest -m integration -n 0 -s
```

If Codex asks for authorization, follow the instructions in the terminal. Codex stores your session outside the repository.

### Start the service

In the same terminal, run:

```bash
python -m app.main
```

The service checks your quota at startup and waits ten minutes between checks. **It can send a prompt and consume quota on the first check.** Press `Ctrl+C` to stop the service.

## Configuration

Use [config.yaml](src/config/config.yaml) to set the polling interval, detection margin, model and reasoning effort. To use a different file, set `APP_CONFIG_FILE` to its path before starting the service.

## Testing and deployment

The [deployment workflow](.github/workflows/build-and-deploy.yaml) runs the unit tests on every push to `main`. If they pass, it publishes a Linux ARM64 image and deploys the service with [Docker Compose](ops/docker/docker-compose.yml).

## Project documentation

[Source code](src/README_src.md) · [Tests](tests/README_tests.md) · [Automation](.github/README_github.md) · [Operations and deployment](ops/README_ops.md)

## License

[MIT](LICENSE)
