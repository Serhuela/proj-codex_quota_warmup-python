# Flujos de trabajo

Estos flujos de GitHub Actions trabajan con el código de [Serhuela/proj-codex_quota_warmup-python](https://github.com/Serhuela/proj-codex_quota_warmup-python):

- [`unit-tests.yaml`](unit-tests.yaml): ejecuta las pruebas unitarias con cada `push` a una rama distinta de `main`. En `main`, lo invoca el flujo de despliegue.
- [`build-and-deploy.yaml`](build-and-deploy.yaml): con cada `push` a `main`, ejecuta las pruebas unitarias. Si pasan, construye la imagen ARM64, la publica con la etiqueta `latest` en [serhuela/codex-quota-warmup](https://hub.docker.com/r/serhuela/codex-quota-warmup) de Docker Hub y la despliega en BigOCI.
