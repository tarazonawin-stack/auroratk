# AuroraTK y ECC · Comparación técnica

Inspección estática del [commit c4c6251 de ECC](https://github.com/affaan-m/ECC/tree/c4c62511b968f32cba284b51437eff9eb7d5935f) del 15 de diciembre de 2026. Licencia MIT, © 2026 Affaan Mustafa. Se contaron 328 archivos con el patrón skills/<nombre>/SKILL.md. No se ejecutó ECC ni se incorporó código externo.

## Decisiones a partir del código

- En ECC, `docs/design/context-profiles.md` separa selección, instalación y autoridad. En AuroraTK la selección solo muestra documentos. No cambia permisos ni desactiva reglas.
- `scripts/hooks/session-start.js` limita el contexto inicial a 8000 caracteres por defecto. Adoptamos ese presupuesto inicial ajustable con salida completa o error, para evitar cortar condiciones de una regla.
- `skills/context-budget/SKILL.md` distingue el contexto activo del inventario instalado. Aquí medimos caracteres de texto, sin atribuirles ahorro de tokens ni cambios en el contexto del agente.

Desde la raíz del kernel, `python -B aurora.py context` muestra el índice. Usar `python -B aurora.py context R02 --profile stack-python` para consultar una regla y un perfil, o `python -B aurora.py context --resume` para leer el estado local si existe. Ajustar con `--budget 12000`. La selección de R02 y Python produjo 4425 caracteres. El núcleo completo en español tiene 30397 caracteres sin perfiles. El selector no expande referencias cruzadas.

| Necesidad | ECC | AuroraTK en esta rama |
|---|---|---|
| Trabajar con distintos agentes | Integraciones para Codex, Claude Code, Cursor y otros | Instrucciones comunes y dos habilidades compartidas para Codex y Claude |
| Reanudar sesiones | Memoria y aprendizaje mediante patrones llamados instincts | Estado explícito, decisiones y evidencia revisables |
| Elegir procedimientos | Catálogo amplio de habilidades y agentes | Perfiles por tecnología, país y producto. Dos procedimientos bajo demanda |
| Controlar entregas | Herramientas y flujos para el agente | Reglas versionadas, sincronización, riesgo de PR y pruebas de CI |

Adoptamos la distribución selectiva desde una fuente común. Conservamos la revisión de cambios en instrucciones. Antes de automatizar aprendizaje o añadir agentes, medir su utilidad.

## Uso local

### Configuración y medición

En Python 3.11 o posterior, el selector lee la tabla `[context]` de `aurora.toml`. `budget` limita caracteres (8000 por defecto), `lessons` limita notas (3) y `profiles` permite indicar perfiles predeterminados para tareas, por ejemplo `["stack-python"]`. Una selección manual de perfiles sustituye los predeterminados. El modo `interfaz` siempre incluye tipo-web. La sincronización conserva configuraciones existentes.

Ejecuta `python -B aurora.py context --task interfaz`. Para medir tokens añade `--tokens` con tiktoken disponible. La primera ejecución puede descargar el vocabulario o200k_base. La tokenización es local. El comando habitual usa solo la biblioteca estándar.

| Documentación probada | Tokens del núcleo y perfil web | Tokens de la selección |
|---|---:|---:|
| AuroraTK 4.0.1 | 8368 | 884 |
| GPEXT con núcleo 3.0.0 | 7953 | 809 |

Medición del 15 de diciembre de 2026 con tiktoken 0.14.0. Se sumaron los conteos independientes de KERNEL.md y perfiles/tipo-web.md. En una carpeta temporal con ambos documentos y el selector se midió la respuesta para interfaz sin lecciones. La comparación excluye el historial, las herramientas y las instrucciones del sistema. No se ejecutó la aplicación GPEXT.

Para evaluar una pantalla registra flujo, dispositivo, ancho, resultado y evidencia. Prueba navegación por teclado, foco visible, zoom al 200 %, carga, vacío, error con reintento y contenido largo. Revisa 360 px y escritorio. Repite Lighthouse tres veces en condiciones iguales y registra la mediana frente a los límites de tipo-web. Evalúa INP con datos reales por separado.

### Selección de tareas y pruebas

La versión 5.0 reconoce «Revisa la interfaz» como revisión visual. Si el presupuesto impide incluir un perfil en una tarea, muestra la consulta pendiente. Solicita el perfil por separado antes de finalizar el trabajo. Las reglas y habilidades se conservan completas.

Con `python -B aurora.py context --team --request "Implementa la interfaz"` el coordinador recibe una secuencia JSON. Cada etapa indica su dependencia, rol, habilidad y necesidad de revisión independiente. El entorno de agentes ejecuta la delegación autorizada. La CLI no llama modelos ni aprueba entregas. Si la revisión detecta un defecto, vuelve a implementación y repite la revisión antes de cerrar.

El kernel recuerda automáticamente qué suites fallaron en `.aurora-checks`, excluido de Git. El siguiente `affected` amplía la verificación a todas las pruebas. Un éxito completo borra el historial de fallos. Las lecciones de diseño siguen requiriendo evidencia y revisión humana.

Usa `python -B aurora.py context --request "Revisa los cambios"` o, en un proyecto sincronizado, `python -B scripts/aurora_context.py --request "Revisa los cambios"`. El selector busca palabras y frases en español e inglés, sin enviar el texto a servicios externos. Evita datos privados en argumentos de terminal. Si reconoce varias tareas, ninguna o una negación conocida, pide una selección explícita. `--task` prevalece. La sugerencia solo muestra documentación.

En el repositorio del kernel, `python -B aurora.py affected --plan` enumera las suites propuestas. Quita `--plan` para ejecutarlas. Compara el árbol de trabajo con HEAD e incluye archivos nuevos sin ignorar. No considera cambios ya confirmados en la rama. Para documentación conocida y herramientas locales selecciona las pruebas rápidas. Para plantillas añade sincronización, tamaño y hook. Una ruta sin clasificación activa todas las pruebas. Usa `full` antes de entregar.

ECC prioriza sesiones del mismo directorio de trabajo y pondera recomendaciones por confianza y relevancia en `scripts/hooks/session-start.js`. AuroraTK consulta únicamente los documentos de esta copia. El índice muestra las descripciones de las habilidades. Para leer una completa usa `python -B aurora.py context --skill cerrar-sesion`.

Con `python -B aurora.py context --resume R13` se recupera el estado y hasta tres lecciones distintas en orden inverso de registro. Usa `--lessons` en lugar de `--resume` para omitir el estado. Basta una etiqueta coincidente. Sin selección se busca general. Las líneas de docs/LECCIONES.md admiten hasta 400 caracteres tras las etiquetas. Las notas pasan por revisión de Git. No hay captura automática de chats.

Desde la raíz del kernel, con Python 3.13, Git y Bash, ejecutar `python -B aurora.py doctor` para entorno, recuento de palabras y diferencias de espacios. Usar `quick` para contratos y distribución, y `full` para todas las pruebas locales. El CI también mide el tamaño del PR contra su rama base. El comando es del repositorio fuente.

## Adopción desde esta rama

Elige una tarea con `python -B aurora.py context --task revisar` en el kernel o `python -B scripts/aurora_context.py --task revisar` en un proyecto sincronizado. El selector añade las lecciones pertinentes y admite `--resume`. No inicia sesiones ni aprueba cambios.

| Tarea | Selección |
|---|---|
| analizar | Analista y R01 |
| planificar | Coordinador y R02 |
| implementar | Especialista con encargo delimitado y R03 |
| revisar | Revisor y R12 |
| avance | Informe de progreso |
| cerrar | Procedimiento de cierre |
| pr-riesgo-2-3 | Procedimiento para recoger la frase del responsable |

El proyecto conserva su propio selector, sus roles en docs/roles y su memoria en docs/LECCIONES.md. La sincronización crea solo las plantillas ausentes. Revisa las diferencias al actualizar. Las etiquetas de memoria corresponden a reglas, perfiles y habilidades. Sin etiquetas específicas se consulta general.

- La sincronización crea habilidades de Codex en `.agents/skills/` solo cuando faltan. Comparar las existentes con `plantillas/skills/` al actualizar. La copia de Claude sigue gestionada por el kernel.
- Revisar manualmente las diferencias de AGENTS.md y del flujo Django existente. La sincronización conserva ambas plantillas personalizadas.
- Django admite KERNEL_STAGE de 1 a 3. Configurar BUSINESS_MODULES_READY=true al incorporar lógica de negocio en etapa 1. Desde etapa 2 la cobertura se exige siempre. En etapa 3 se habilita mutación semanal o manual.
- KERNEL_LEVEL admite ligero, estandar (predeterminado) y estricto, igual que pr_check.py. MUTATION_THRESHOLD puede subir el mínimo de 60 o 75 hasta 100. Revisar los módulos medidos en pyproject.toml.
- No usar la etiqueta publicada 4.0.1 para verificar una copia experimental distinta. Probar en un directorio temporal antes de adoptar una versión publicada compatible.

## Cómo evaluar el cambio

Repetir una corrección, un cambio visual y una modificación de lógica con la misma base y modelo. Registrar tiempo, tokens de entrada reales, intervenciones humanas, pruebas y retrabajo. Comparar las medianas de tres repeticiones por caso. En interfaces comprobar teclado, móvil, escritorio y estados de carga, vacío y error. Mantener las mismas condiciones de aceptación.
