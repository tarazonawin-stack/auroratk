# Piloto de adopción de AuroraTK 5 · Adoption pilot

Segunda fase · Con la referencia local v5.0.0-rc.1 se ejecutaron sync, check y las seis pruebas originales de GPEXT de tests/test_kernel_mutation_threshold.py sobre el módulo distribuido en un directorio temporal. Seis aprobadas. No se ejecutaron Django, base de datos ni CI remoto.

Second phase · Local v5.0.0-rc.1 passed sync, check and all six original GPEXT mutation threshold tests against the distributed module in a temporary directory. Django, database and remote CI were outside this run.

15 de diciembre de 2026 · Windows, Python 3.13.12 con `-I -B`. Se usaron 14 documentos de `docs/kernel/` de GPEXT 3.0.0 (Markdown y SHA256SUMS) en una carpeta temporal vacía. La copia de trabajo del núcleo aún declaraba 4.0.1 durante esta prueba.

December 15, 2026 · Windows, Python 3.13.12 with `-I -B`. The isolated fixture contained only 14 kernel documents from GPEXT (kernel 3.0.0). The local working tree still identified itself as 4.0.1 at test time.

| Comprobación · Check | Resultado observado · Observed outcome |
|---|---|
| Adopción · Adoption | `kernel_sync.py sync --from <kernel>` y `check` desde la copia temporal · Both passed in the temporary directory |
| Selección · Routing | Las ocho tareas devolvieron contexto · All eight tasks returned context |
| Petición · Request | «Revisa los cambios» coincidió con `--task revisar`. «Analiza y revisa» devolvió código 2 sin contexto · Single intent matched, ambiguous request rejected |
| Integridad · Integrity | Alterar la copia de KERNEL.md hizo fallar `check` con código 1. Repetir `sync` restauró la copia y `check` pasó · Local drift detected and repaired |
| Persistencia · Persistence | Se conservaron byte por byte los ejemplos locales de AGENTS.md, aurora.toml, ESTADO.md y LECCIONES.md · All four synthetic customizations preserved |
| Memoria · Recall | `--task implementar --resume` recuperó el estado y la nota R03. La revisión excluyó esa nota · State restored, R03 note limited to relevant work |
| Origen · Source | Las 14 sumas SHA-256 originales coincidieron al terminar · All original hashes unchanged |

El piloto confirma la adopción documental local. No ejecutó GPEXT, sus flujos de usuario ni CI remoto. Falta repetir sobre la versión candidata definitiva antes de afirmar compatibilidad de la aplicación.

This validates local documentation adoption only. GPEXT, user journeys and remote CI were not run. Repeat on the final candidate before claiming application compatibility.
