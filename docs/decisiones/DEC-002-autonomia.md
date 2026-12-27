# DEC-002 · Autonomía y migración · Autonomy and migration

Versión 5.0.0 · Fecha 2026-12-27 · El dueño pidió publicarla y prepararla en partes · *The owner asked to publish it, prepared in parts.*

GPEXT mantenía una interpretación paralela del proceso (DEC-001). En el piloto la copia 3.0 no incluía selector y una revisión con perfil Python excedía el presupuesto de 8000 caracteres del selector nuevo. R13 limitaba el archivo de instrucciones pero no la suma de perfiles. Se conservan las reglas completas y se señalan perfiles que requieren otra consulta.

GPEXT had its own parallel process (DEC-001). Its 3.0 copy lacked a selector. A Python review exceeded the new selector's 8000 character budget. R13 limited instructions but not combined profiles. Keep rules intact and flag deferred profiles.

La solicitud completa sustituye una spec duplicada. La evidencia solo se reutiliza para el mismo árbol, alcance y entorno. R02 mantiene los topes de CI. El proyecto indica en AGENTS.md los idiomas ofrecidos, con ES/EN por defecto. Las aprobaciones para integrar y publicar se mantienen.

A complete request replaces duplicate specs. Reuse evidence only for the same tree, scope and environment. R02 CI limits remain. Record offered languages in AGENTS.md, defaulting to ES/EN. Merge and release approvals still apply.

Para migrar usa una copia temporal, sincroniza con una referencia candidata explícita y ejecuta check. Revisa diferencias del selector, habilidades, AGENTS.md y CI antes de integrar. Para volver atrás restaura las plantillas y la versión fijada desde el estado previo. No apuntes un CI remoto a una etiqueta sin publicar.

Migrate in a temporary copy with an explicit candidate reference and run check. Compare selector, skills, AGENTS.md and CI before merging. Restore templates and the previous pin together to roll back. Do not point remote CI at an unpublished tag.
