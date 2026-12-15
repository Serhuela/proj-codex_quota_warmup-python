# Configuración

Aquí van los ficheros de configuración que se distribuyen con la aplicación.
La lectura del YAML pertenece a [`utils/`](../utils/README_utils.md) y cada módulo valida los parámetros que usa.

- [`config.yaml`](config.yaml): define los valores comunes en `default` y los perfiles que selecciona `APP_ENV`: `development` (por defecto) y `production`.

Para usar otro fichero, indica su ruta en `APP_CONFIG_FILE`.
