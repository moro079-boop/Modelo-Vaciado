---
name: cerrar-sesion
description: Cierra una sesión de trabajo en un repositorio: actualiza la bitácora (CHANGELOG/BITACORA), docs/siguiente-sesion.md y docs/pendientes.md con evidencia real, comprueba versión y reglas del proyecto, hace commit, push y abre el PR en borrador. Úsala al terminar cualquier avance, en la misma sesión donde se hizo el trabajo.
disable-model-invocation: true
argument-hint: "[repositorio]"
---

# Cerrar sesión

Se ejecuta **en la sesión donde se hizo el trabajo**: el registro necesita las decisiones tomadas en la conversación, que no están en el diff. Mapa de rutas, bitácoras e identificadores: `.claude/skills/_comun/repos.md`. Si el trabajo tocó varios repositorios, repetir por cada uno.

## Procedimiento

1. **Inventario del cambio.** `git status`, `git diff origin/main...HEAD --stat` y la conversación: qué se pidió, qué se decidió y quién lo decidió (con fecha de `date`, nunca inventada), qué quedó sin hacer.
2. **Comprobaciones previas** (informar el resultado real; no modificar pruebas para ocultar divergencias):
   - pruebas del repositorio (`ejecutar-verificacion`), con comando, entorno y cifras (`N passed, M skipped`), incluyendo fallos y omisiones;
   - `auditar-procedencia` si cambiaron datos, coeficientes, tasas o carpetas de sólo lectura;
   - `estilo-documentos` para cada documento editado (sección 8 de `docs/estilo-de-documentos.md`);
   - no hay cachés, credenciales, entornos ni reportes generados entre los archivos a subir.
3. **Bitácora.** Una entrada nueva con el identificador siguiente (`EAF-`, `MV-`, `CAM-`; SGW: título con fecha y versión, arriba de todo; Fenix: `docs/bitacora-fenix.md`). Contenido: motivo (la decisión del usuario, con su fecha, si la hay), resultado, versión, impacto numérico, **evidencia** (comando y salida real) y pendientes. Cambio sustancial: usar `docs/plantilla-cambio.md`. Las decisiones del usuario que fijan un valor o un criterio se registran con quién las tomó.
4. **Estado.** Actualizar `docs/siguiente-sesion.md` (estado con fecha y última verificación) y `docs/pendientes.md` (SGW: la lista numerada de `CLAUDE.md`; LWD: `docs/estado-verificacion.md`). No cerrar decisiones abiertas por iniciativa propia: se dejan abiertas o se avanza con un valor provisional declarado como tal.
5. **Versión.** Si el cambio mueve un resultado, un formato o agrega una capacidad, **proponer** al usuario subir la versión según el criterio del repositorio y esperar su respuesta. No subirla por iniciativa propia. Si se sube, un solo lugar y `nueva-version`.
6. **Instrucciones.** Si la sesión cambió ramas, versiones en curso o reglas, actualizar la línea correspondiente de `CLAUDE.md`/`AGENTS.md` (sólo lo que cambió).
7. **Entrega.** Commit con mensaje que explique el cambio y el pie de atribución de la sesión; `git push -u origin <rama de la sesión>` (reintentos con espera si hay error de red); si no hay PR abierto, crearlo **en borrador** con la plantilla del repositorio si existe, y suscribirse con `subscribe_pr_activity`.
8. **Informe final** corto: archivos tocados, resultado de las pruebas, lo que quedó pendiente y el enlace al PR (formato `[owner/repo#N](url)`).
