# Credenciales de GitHub Actions

Aquí se documentan los secretos que necesita el workflow para publicar la imagen y desplegarla en BigOCI. El inventario contiene solo nombres y descripciones; el script solicita los valores sin mostrarlos.

El script detecta el repositorio GitHub a partir de la raíz del repositorio que contiene el propio script, así que también se puede invocar desde otro directorio.

Con GitHub CLI (`gh`) y `jq` instalados, y una sesión autorizada para administrar los secretos del repositorio:

```bash
gh auth login
bash ops/credentials/configure_github_secrets.sh
```

Los secretos se ocultan y muestran un asterisco por carácter al escribir o pegar; el asterisco confirma la entrada, no revela el valor. Pulsa Enter sin introducir nada para conservar un secreto existente. Para `REMOTE_SSH_KEY`, introduce la ruta visible a un archivo de clave privada legible y no vacío; el script envía el contenido del archivo a GitHub.
