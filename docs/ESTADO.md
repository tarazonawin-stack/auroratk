# AuroraTK · Estado local / Local status

## Hecho y verificado / Verified
- Candidata local 5.0.0 sobre 4.0.1. Caso, migración y límites en docs/decisiones/DEC-002-autonomia.md. Piloto y seis pruebas de GPEXT en docs/PILOTO-5.md.
- Local 5.0.0 candidate based on 4.0.1. See DEC-002 for migration and docs/PILOTO-5.md for the six GPEXT tests.
- Imagen de referencia / Reference image: `python:3.13-trixie@sha256:80f8a540be36b8fb1251fea043e42ce01539c45232e5d7b032d79f9b0dcb3efc`.

## En curso / In progress
- Ocho tareas y coordinación por fases. Mediciones de contexto en docs/ECC.md.
- Eight tasks and phased coordination. Context measurements in docs/ECC.md.
- ECC c4c6251 estudiado por separado. Selector local de contexto en aurora.py. Falta evaluar tokens reales y tiempos en tareas equivalentes.
- ECC c4c6251 reviewed separately. Local context selector in aurora.py. Actual token use and timings on matched tasks remain unmeasured.
- GitHub: tarazonawin-stack/auroratk, rama codex/fluidez-windows, base 92923d9. Candidata sin publicar como versión. Pruebas locales en Windows: 216 correctas, 9 omitidas.
- GitHub: tarazonawin-stack/auroratk, branch codex/fluidez-windows, baseline 92923d9. Unreleased candidate. Local Windows tests: 216 passed, 9 skipped.

## Siguiente paso / Next step
- Verificar en Linux los casos omitidos en Windows y comprobar el CI antes de proponer la integración.
- Verify the skipped Windows cases on Linux and check CI before proposing integration.

## Límites / Limits
- Windows no reproduce todas las operaciones de archivos de Linux. Para verificar reversiones se necesita Git con `merge-tree --merge-base`.
- Windows cannot reproduce every Linux file operation. Revert checks require Git with `merge-tree --merge-base`.
