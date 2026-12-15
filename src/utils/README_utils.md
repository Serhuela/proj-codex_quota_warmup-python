# Utilidades

Aquí van las utilidades que comparten varios paquetes del proyecto.

- [`configuration.py`](configuration.py): `Configuration` lee el [YAML que le indica la aplicación](../config/README_config.md). Las variables de entorno tienen prioridad sobre el perfil activo y este sobre `default`.
- [`custom_logging.py`](custom_logging.py): `get_logger(__name__)` devuelve el logger del módulo con nivel `DEBUG` en desarrollo e `INFO` en los demás entornos.
