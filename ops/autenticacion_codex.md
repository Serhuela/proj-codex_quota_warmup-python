# Autenticación de Codex

Desarrollo y producción usan el inicio de sesión de ChatGPT por dispositivo. Cada entorno guarda su propia sesión. Si usas la misma cuenta y el mismo espacio de trabajo, ambos comparten la cuota.

Antes del primer acceso, habilita el [inicio de sesión por código de dispositivo](https://developers.openai.com/codex/auth) en los ajustes de seguridad de ChatGPT. En un espacio de trabajo administrado, el administrador controla este permiso.

## Desarrollo local

Para el primer acceso, sigue la [preparación del entorno](dev/preparacion_entorno.md). En las siguientes sesiones, [activa el entorno](dev/sesion_desarrollo.md) para que Codex CLI use el directorio de credenciales del proyecto.

Con `CODEX_HOME` configurado en esa terminal, puedes consultar el estado sin arrancar la aplicación:

```bash
codex login status
```

## Producción en BigOCI

Tras el primer despliegue, conéctate por SSH a BigOCI y consulta los logs del contenedor:

```bash
docker logs --tail 50 -f codex-quota-warmup
```

Abre la URL en tu navegador local e introduce el código más reciente. Mantén los logs en privado mientras el código esté activo. Cuando aparezca la confirmación, pulsa Ctrl+C para dejar de seguir los logs. El contenedor sigue en marcha.

Comprueba la sesión desde BigOCI:

```bash
docker exec codex-quota-warmup codex login status
```

El volumen `codex-home` conserva la sesión en `/var/lib/codex` entre despliegues. Solo tienes que repetir el acceso si la sesión deja de ser válida o se pierde el volumen. No copies credenciales de desarrollo a BigOCI ni a GitHub Actions.
