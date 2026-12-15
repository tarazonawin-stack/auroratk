# Lecciones verificadas del kernel

Añade al final una línea por hallazgo reproducible con etiquetas, síntoma, solución y evidencia. Usa etiquetas de regla, perfil, habilidad o general. Corrige o retira entradas obsoletas en revisión. Este documento se comparte por Git. Excluye conversaciones, datos personales y secretos.

- [general, R13, stack-python] En Windows la salida redirigida de context fallaba con caracteres fuera de cp1252. La salida explícita en UTF-8 conserva las reglas y los perfiles. Evidencia en tests/test_operation.py, test_selective_context.
- [R03, stack-python] En Django la cobertura puede activarse desde etapa 1 con BUSINESS_MODULES_READY=true. Revisar el alcance en pyproject.toml. Evidencia en perfiles/ci/python-django.yml.
