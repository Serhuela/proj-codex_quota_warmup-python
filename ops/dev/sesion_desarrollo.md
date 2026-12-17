# Sesión de desarrollo

## 1. Activa el entorno en cada terminal nueva

Desde la raíz del proyecto:

```bash
source .venv/bin/activate
export CODEX_HOME="$HOME/.local/share/codex-quota-warmup"
```

Si falta `.venv/`, sigue la [preparación del entorno](preparacion_entorno.md).

Si han cambiado las dependencias:

```bash
python -m pip install -e . --group dev
```

## 2. Ejecuta las pruebas

Unitarias:

```bash
pytest
```

Integración: solo consultar cuotas.

```bash
pytest -m integration -n 0 -s
```

Solo envío real (puede consumir cuota):

```bash
pytest -m quota -n 0 -s
```

## 3. Arranca la aplicación

```bash
python -m app.main
```
