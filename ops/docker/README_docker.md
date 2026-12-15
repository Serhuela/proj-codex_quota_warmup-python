# Docker

Aquí van la definición de la imagen y la configuración del contenedor. Codex CLI se instala dentro de la imagen; `CODEX_HOME` se monta en un volumen persistente para conservar la sesión entre reinicios. GitHub Actions publica la imagen en Docker Hub y el contenedor consume esa imagen.

## Arranque local

Desde la raíz del proyecto, construye la imagen y arranca el contenedor:

```bash
docker build -f ops/docker/Dockerfile -t serhuela/codex-quota-warmup:latest .
docker compose -f ops/docker/docker-compose.yml up -d
```

Para seguir los logs desde cualquier directorio:

```bash
docker logs -f codex-quota-warmup
```

En el primer arranque, inicia sesión con la URL y el código que aparecen en los logs. Trata esos logs como privados mientras el código esté activo.

Para el primer acceso tras el despliegue, consulta la [guía de autenticación en BigOCI](../autenticacion_codex.md#producción-en-bigoci).

## Parada

Desde la raíz del proyecto, detén y elimina el contenedor **sin perder la sesión de Codex**:

```bash
docker compose -f ops/docker/docker-compose.yml down
```

Para borrar también la sesión, usa este comando en su lugar. **Elimina el volumen `codex-home`** y tendrás que volver a iniciar sesión en el próximo arranque.

```bash
docker compose -f ops/docker/docker-compose.yml down -v
```
