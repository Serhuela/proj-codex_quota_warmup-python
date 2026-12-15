# Convenciones del proyecto

Estas reglas se aplican a todo el repositorio. El proyecto es un servicio en Python para supervisar las ventanas de cuota de Codex de cinco horas y semanal.

## Forma de trabajo

- Antes de editar, lee `README.md` y los documentos pertinentes, consulta `git status` y respeta los cambios existentes.
- Trabaja en tandas pequeñas y fáciles de revisar. Una tanda puede tocar varios ficheros si forman parte del mismo cambio. Evita acumular cambios pendientes de revisión.
- Cuando crees un fichero, empieza con lo mínimo que tenga sentido para la tarea actual. Amplíalo en tandas posteriores según haga falta.
- Da respuestas breves y concretas. Al explicar código o diseño, empieza por su propósito y sus responsabilidades principales.

## Git, GitHub y entorno

- Usa Git y GitHub solo para consultas. No ejecutes operaciones que cambien el estado local o remoto, como `git add`, `git commit`, `git fetch` o `git push`, ni publiques o modifiques contenido en GitHub por ningún medio. Si hace falta una operación de escritura, da al usuario el comando o las instrucciones para que la ejecute.
- El usuario revisa cada tanda antes de incorporarla al stage. Trata los cambios en stage como aprobados y limita la revisión de cambios pendientes a los cambios fuera de stage y a los ficheros nuevos, salvo petición expresa.
- No crees ni modifiques el entorno virtual ni instales, actualices o sincronices dependencias. Si falta una herramienta o dependencia, indica al usuario el comando que debe ejecutar. Edita los ficheros declarativos de dependencias solo cuando formen parte del encargo.

## Código Python

- Prioriza nombres descriptivos, flujo explícito y funciones fáciles de leer. Divide las expresiones complejas en pasos cuando ayude a entenderlas y evita abstracciones sin un beneficio claro.
- Escribe comentarios y docstrings en castellano. Documenta el propósito de cada módulo, clase, función y método. Usa el estilo Google en funciones y métodos, con `Args:`, `Returns:`, `Raises:` y `Yields:` según corresponda. Documenta también los efectos secundarios y las limitaciones cuando sean relevantes.
- Usa f-strings para interpolar valores, incluidos los mensajes de log y de excepción. Mantén como literales normales las cadenas sin interpolación.

## Pruebas

- Organiza `tests/` por tipo de prueba, por ejemplo, `tests/unitarios/` y `tests/integracion/`. Dentro de cada tipo, replica la estructura del código.
- Siempre que sea posible, dedica cada fichero de pruebas a un solo módulo. Conserva su nombre y añade el sufijo `_test` antes de la extensión: `quota.py` → `quota_test.py`.
- Empieza cada fichero de pruebas con un resumen del módulo que verifica, los comportamientos cubiertos y los que quedan fuera de alcance.

## Documentación

- Escribe los README en castellano, en presente y de forma concisa. El `README.md` de la raíz presenta el proyecto en GitLab y explica cómo usarlo.
- El README de una subcarpeta explica qué tipo de contenido se encuentra allí y da criterios para decidir qué ficheros nuevos pertenecen a esa carpeta y cuáles deben ir en otro sitio. Describe el propósito de la carpeta de forma que siga siendo válido aunque cambie su contenido. Usa ejemplos si ayudan a aclarar el criterio, sin convertir el README en un inventario ni en un informe de avance.
- NO modifiques el README de una subcarpeta salvo si cambia el propósito de la carpeta, cambian los criterios para decidir qué ficheros pertenecen a ella, hay que mantener un enlace o el usuario lo solicita explícitamente.
- Añadir, eliminar o modificar clases, funciones, parámetros de configuración o funcionalidades no justifica por sí solo actualizar el README de la subcarpeta.
- Nombra los README de subcarpetas `README_<nombre_de_la_carpeta>.md`, con el nombre exacto de la carpeta que los contiene. Por ejemplo, `tests/README_tests.md`. Enlázalos desde el README superior y deja los detalles en el README correspondiente.
- Si existen artefactos generados, edita su fuente y regénéralos con la herramienta correspondiente. Si falta la herramienta, informa al usuario.

## Cuotas de Codex

- Distingue entre consultar el estado de una cuota y enviar una solicitud que pueda consumirla.
- Comprueba el efecto de un envío comparando las horas de reinicio antes y después. Una respuesta del modelo, por sí sola, no demuestra que haya empezado una ventana nueva.
- No escribas credenciales ni tokens en el repositorio ni en los registros.
