# Primer día: preparación del entorno

Usa esta guía una vez por equipo. Si ya tienes el proyecto configurado, pasa a [Sesión de desarrollo](sesion_desarrollo.md).

## 1. Comprueba los requisitos

Con el repositorio descargado, abre Bash en la raíz del proyecto, donde está `pyproject.toml`. Necesitas [pyenv y las dependencias de compilación de Python](https://github.com/pyenv/pyenv#installation), y [Node.js con npm](https://nodejs.org/) para instalar Codex CLI.

```bash
pyenv --version
node --version
npm --version
```

Si falta alguna herramienta, sigue su enlace de instalación antes de continuar.

## 2. Crea el entorno de Python

El repositorio fija Python 3.13.7 en [`.python-version`](../../.python-version). Desde la raíz, instala esa versión si falta y crea el entorno virtual:

```bash
pyenv install -s 3.13.7
pyenv exec python -m venv .venv
source .venv/bin/activate
python --version
```

Comprueba que aparece `Python 3.13.7`. El entorno virtual se guarda en `.venv/`, que Git ignora.

Para instalar el proyecto en modo editable junto con las herramientas de desarrollo, actualiza pip e instala el grupo `dev`:

```bash
python -m pip install --upgrade pip
python -m pip install -e . --group dev
```

La instalación editable permite modificar el código sin reinstalar el proyecto tras cada cambio.

Comprueba la instalación con las pruebas unitarias. No requieren una sesión de Codex:

```bash
python -m pytest tests/unitarios
```

## 3. Prepara Codex CLI

Comprueba si ya está instalado:

```bash
codex --version
```

Si falta, instala la versión de la [imagen de producción](../docker/Dockerfile) en tu directorio de usuario. Así npm no necesita permisos de escritura en `/usr/local`:

```bash
npm install -g --prefix "$HOME/.local" @openai/codex@0.177.4
codex --version
```

Si la instalación termina correctamente pero Bash no encuentra el comando, añade esta línea a `~/.bashrc` y ejecútala también en la terminal actual:

```bash
export PATH="$HOME/.local/bin:$PATH"
```

Habilita el [inicio de sesión por dispositivo](../autenticacion_codex.md) en ChatGPT. En la misma terminal, crea un directorio para la sesión fuera del repositorio y arranca la aplicación:

```bash
export CODEX_HOME="$HOME/.local/share/codex-quota-warmup"
mkdir -p "$CODEX_HOME"
python -m app.main
```

Abre la URL que aparece en la terminal, inicia sesión con ChatGPT e introduce el código de un solo uso. Cuando veas `Hay una sesión de ChatGPT autenticada en CODEX_HOME.`, pulsa Ctrl+C para detener la aplicación. La sesión queda guardada.

La próxima vez empieza directamente por [Sesión de desarrollo](sesion_desarrollo.md).
