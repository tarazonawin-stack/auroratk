# AuroraTK Kernel

Mantén compatible el estándar bilingüe y su distribución. Revisa la rama y los cambios locales antes de editar. Conserva el trabajo ajeno. Para retomar tareas consulta docs/ESTADO.md si existe.

- Para /graphify consulta primero la habilidad graphify instalada.
- Para interfaz web consulta `context --task interfaz`. Configura el presupuesto documental en aurora.toml. En Windows usa UTF-8 y verifica en Linux los casos de sistema de archivos omitidos.
- Durante la edición usa `python -B aurora.py affected --plan` para consultar las pruebas por cambios locales y omite `--plan` para ejecutarlas. Para sugerir un rol usa `context --request "Revisa los cambios"`.
- Para elegir un procedimiento usa `python -B aurora.py context --task TAREA`. El índice enumera las tareas. Reserva implementar para trabajo asignado a un especialista. La selección no activa agentes ni sustituye la revisión independiente.
- Al retomar usa `context --resume` con la regla pertinente. Trata las lecciones como antecedentes que debes verificar. Al cerrar registra en docs/LECCIONES.md solo hallazgos nuevos reproducibles con evidencia. Consulta habilidades con `context --skill NOMBRE`.
- Usa `python -B aurora.py context` para ver el índice y añade reglas o perfiles según la tarea, por ejemplo `context R03 --profile stack-python`. Consulta las referencias cruzadas pertinentes.
- Dentro del objetivo autorizado decide detalles reversibles, reproduce fallos y verifica el resultado. Si una decisión cambia alcance, coste o compatibilidad, continúa lo independiente y consulta solo lo pendiente.
- Lee solo las reglas afectadas de KERNEL.md. Para publicar o cambiar el contrato consulta docs/decisiones/DEC-001-version-4-y-congelacion.md y CONTRIBUTING.md. Mantén paridad ES/EN.
- Las fuentes están en plantillas/ y perfiles/ci/. Prueba la adopción en carpetas temporales. Nunca ejecutes sync sobre este repositorio.
- Al entregar ejecuta `python -B aurora.py full` si la suite completa aún no cubre el estado actual. Usa `doctor` para revisar entorno y presupuesto documental.
- Si el usuario autoriza agentes y hay trabajo independiente, asigna automáticamente el análisis y la revisión a sesiones distintas. Delimita archivos y criterios, espera sus resultados y resuelve discrepancias antes de integrar. Nunca atribuyas revisión independiente a una selección local de texto.
- Distingue pruebas locales, CI remoto y verificaciones pendientes. Respeta las aprobaciones de R12 y R13. No publiques ni despliegues sin autorización.
- Al cerrar registra solo decisiones, evidencia y bloqueos que ayuden a retomar el trabajo.

## Casa y oficina
«Continuemos»: verifica la rama anotada en docs/ESTADO.md, ejecuta git fetch y git status -sb. Solo con rama limpia y seguimiento correcto usa git pull --ff-only. Relee docs/ESTADO.md y resume pendientes. Conserva cambios locales y avisa si hay divergencias.
Al cerrar actualiza docs/ESTADO.md con rama, verificaciones, trabajo local y siguiente paso. Con autorización sube lo acordado y verifica el commit remoto.
