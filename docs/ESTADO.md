# AuroraTK · Estado / Status

## Hecho y verificado / Verified
- 5.0.0 preparada en cuatro PR apilados a partir de la rama `codex/fluidez-windows` (commit 50ce0c6), para cumplir los topes de R02. Caso y migración en docs/decisiones/DEC-002-autonomia.md. Piloto en docs/PILOTO-5.md.
- 5.0.0 prepared as four stacked PRs from `codex/fluidez-windows` (commit 50ce0c6) to meet the R02 caps. See DEC-002 and docs/PILOTO-5.md.
- La suite completa de 50ce0c6 pasó en Linux el 2026-12-27 (225 pruebas). Corregido después: KERNEL_LEVEL usa los mismos nombres en los dos flujos.
- The full suite of 50ce0c6 passed on Linux on 2026-12-27 (225 tests). Fixed later: KERNEL_LEVEL uses the same names in both workflows.

## Siguiente paso / Next step
- Revisión de otra sesión y aprobación del dueño en cada PR, en orden. Después, etiqueta v5.0.0.
- Independent review and owner approval on each PR, in order. Then tag v5.0.0.

## Límites / Limits
- Windows no reproduce todas las operaciones de archivos de Linux. Para verificar reversiones se necesita Git con `merge-tree --merge-base`.
- Windows cannot reproduce every Linux file operation. Revert checks require Git with `merge-tree --merge-base`.
- No se ejecutó la aplicación GPEXT con esta versión. / GPEXT itself was not run with this version.
