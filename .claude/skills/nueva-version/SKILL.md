---
name: nueva-version
description: Prepara una versión nueva en uno de los siete repositorios (Fenix v1.x y Site en Modelo-1D-TT, LWD-EAF, Ladle-Wear-Diagnosis-, Modelo-Vaciado, Slide-Gate-Wear-Model, Modelo-Chatarra-NTE, Modelo-Desgaste-SEN): congela la anterior si el repositorio lo exige, sube la versión en su único lugar, actualiza README, bitácora, documentos de versión y CLAUDE.md, y verifica contra la anterior. Úsala sólo cuando el usuario pida la versión nueva.
disable-model-invocation: true
argument-hint: "<repositorio> <número de versión>"
---

# Nueva versión

No se cambia ninguna versión por iniciativa propia: se ejecuta cuando el usuario la pide, con el número dicho por él o **propuesto y confirmado** según el criterio del repositorio. Mapa: `.claude/skills/_comun/repos.md`. La versión vive **sólo** en el archivo indicado; en ningún otro sitio se escribe a mano.

## Pasos comunes

1. Leer `CLAUDE.md`/`AGENTS.md`, `CONTRIBUTING.md` y el documento de versiones del repositorio. Ejecutar la batería actual y guardar el resultado de referencia (`ejecutar-verificacion`).
2. Aplicar el cambio de versión (según repositorio, abajo) y la entrada de bitácora con evidencia.
3. Verificar: la prueba de versión del repositorio (si existe), la batería completa y, si el cálculo no debe cambiar, que el resultado es idéntico al de la versión anterior (bit a bit donde el proyecto lo exige). Declarar las diferencias que haya.
4. Cerrar con `cerrar-sesion`.

## Por repositorio

- **Modelo-1D-TT (Fenix, vía C; Site, vía S):** cada versión vive en su carpeta congelada.
  1. Copiar la carpeta de la versión en curso a `proyectos/Fenix/Fenix vX.Y/` (Site: `proyectos/Site/…`).
  2. En la nueva: `modelo_termico/__init__.py` (`NOMBRE`, `VIA`, `__version__`; el nombre de la carpeta y el que muestra el programa deben coincidir), README, nueva sección en `diseno.md`, y una prueba `verificacion/prueba_vXY.py` que compare con la anterior.
  3. En la anterior: marcarla «Archivada, no se toca» (no se edita su código).
  4. Actualizar la lista de versiones del `CLAUDE.md` (una línea por versión, con fecha y la frase de la decisión del usuario) y el índice de `docs/bitacora-fenix.md`.
  5. Antes de numerar, mirar las ramas y PR abiertos (`revisar-ramas`): puede haber otra sesión creando la misma versión.
- **LWD-EAF:** `lwd_eaf/__init__.py` y fila nueva en la tabla de `docs/versiones.md` (PATCH: no cambia resultados ni formatos; MINOR: capacidad nueva o cambio de números); entrada `EAF-NNN`; la prueba `test_la_version_…` debe pasar.
- **Modelo-Vaciado:** `modelo_vaciado/__init__.py` y `docs/versiones.md`; entrada `MV-NNN`; el nombre del `.zip` y el del ejecutable salen de ahí.
- **Ladle-Wear-Diagnosis-:** `diagnostico_desgaste/__init__.py`; entrada `CAM-NNN`; actualizar `docs/estado-verificacion.md`. Conservar `float32` y los formatos de Excel y JSON.
- **Slide-Gate-Wear-Model:** `desgaste_vd/__init__.py`; la versión nueva no sobrescribe la anterior; sección «Qué cambia en la v…» del README y entrada arriba de `BITACORA.md`; `verificacion/test_equivalencia.py` debe seguir pasando si cambió `modelo.py`.
- **Modelo-Chatarra-NTE (Scrap):** `scrap/modelo_chatarra/__init__.py` y `scrap/pyproject.toml` (deben coincidir); el cambio de decisiones se registra en `tesis/BITACORA.md`; los ejecutables no se versionan, se publican como Release.
- **Modelo-Desgaste-SEN:** `src/sen_desgaste/__init__.py` y `pyproject.toml` (deben coincidir); registrar el cambio en `docs/pendientes.md` y en el documento de la fase que corresponda; no hay bitácora de versiones propia.
