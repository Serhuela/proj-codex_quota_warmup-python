# Cada día: sesión de desarrollo

## 1. Activa el entorno en cada terminal nueva

Desde la raíz del proyecto, donde está `pyproject.toml`:

```bash
source .venv/bin/activate
export CODEX_HOME="$HOME/.local/share/codex-quota-warmup"
python --version
```

Debe aparecer `Python 3.13.7`. Si falta `.venv/`, sigue la [preparación del entorno](preparacion_entorno.md).

## 2. Ejecuta las pruebas unitarias

```bash
python -m pytest tests/unitarios
```

Las pruebas unitarias no necesitan una sesión de Codex. El informe de cobertura queda en `htmlcov/index.html`.

## 3. Arranca la aplicación

```bash
python -m app.main
```

## Si han cambiado las dependencias

Solo si han cambiado las dependencias de `pyproject.toml` desde tu última sesión, actualízalas con el entorno activo antes de ejecutar las pruebas:

```bash
python -m pip install -e . --group dev
```
