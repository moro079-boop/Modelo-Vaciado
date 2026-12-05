# Mapa de los cinco repositorios

Fuente común de los skills de `.claude/skills/`. Todos los repositorios son de `moro079-boop` en GitHub y, en las sesiones
en la nube, están en `/home/user/<repositorio>`. Si falta alguno, se adjunta con `add_repo` y se clona antes de seguir.
Sólo se usa `gh api` (REST). Este mapa describe el estado al 2026-12-05; ante duda, mandan el `CLAUDE.md`/`AGENTS.md` y los
flujos de `.github/workflows/` del repositorio.

Rama de cada sesión: `proyecto/<nombre>`, que sale de `main` y vuelve por pull request en borrador. Nunca se empuja a otra
rama sin permiso.

## LWD-EAF

- **Ruta:** `/home/user/LWD-EAF`. Bitácora: `CHANGELOG.md`, identificador `EAF-NNN` (el siguiente número se busca en el archivo).
- **Plantilla de cambio:** `docs/plantilla-cambio.md`. **Estado:** `docs/siguiente-sesion.md`, `docs/pendientes.md`, `docs/faltante.md`.
- **Versión:** `lwd_eaf/__init__.py`; reglas y tabla en `docs/versiones.md` (la prueba `test_la_version_…` compara tabla, manual y paquete).
- **Pruebas:** `python -m pytest verificacion -q -p no:cacheprovider` (con ventana: `xvfb-run -a …`; la CI usa `-n auto`), `ruff check .`; autocomprobación y ventana, como en `.github/workflows/pruebas.yml`.
- **Ejecutable:** `python empaquetado/construir.py` y `construir_vaciado.py`. CI Windows: `pruebas.yml` (push y `workflow_dispatch`), artefactos `LWD-EAF-windows` y el de Vaciado-EAF.
- **Sólo lectura:** `referencia/lwd_v1_1/` (copia del LWD; no se modifica el repositorio del LWD desde aquí).
- **Generados:** `python -m herramientas.figuras` (PNG y libros de Excel de `docs/figuras/`, se versionan); `herramientas/figuras_plantas.py`. Nunca a mano.
- **Reglas propias:** decisiones abiertas de `pendientes.md` son del usuario; tasa sin medición de planta = preliminar; signos y coordenadas del horno en `AGENTS.md`.

## Modelo-Vaciado (TapFlow)

- **Ruta:** `/home/user/Modelo-Vaciado`. Bitácora: `CHANGELOG.md`, `MV-NNN`, más reciente arriba.
- **Estado:** `docs/siguiente-sesion.md`, `docs/pendientes.md`, `docs/proyecto.md`. **Plantilla:** `docs/plantilla-cambio.md`.
- **Versión:** `modelo_vaciado/__init__.py` (único lugar); criterio en `docs/versiones.md`.
- **Pruebas:** `python -m pytest verificacion -q -p no:cacheprovider`, `ruff check .`, `python vaciado.py --probar-ventana`.
- **Ejecutable:** `python empaquetado/construir.py`. CI Windows: `pruebas.yml` (push y dispatch), artefacto `TapFlow-windows`.
- **Sólo lectura:** `modelo_vaciado/horno3d/` (copia de LWD-EAF; sólo se tocan las importaciones; ver su `PROCEDENCIA.md`).
- **Generados:** `herramientas/capturas.py`, `herramientas/iconos.py`, `docs/figuras/`.

## Ladle-Wear-Diagnosis- (LWD)

- **Ruta:** `/home/user/Ladle-Wear-Diagnosis-`. Bitácora: `CHANGELOG.md`, `CAM-NNN`; seguir el formato de las últimas entradas.
- **Estado:** `docs/estado-verificacion.md`, `docs/informe-equivalencia.md`; plantilla `docs/plantilla-cambio.md`.
- **Versión:** `diagnostico_desgaste/__init__.py`.
- **Pruebas:** `python -m pytest verificacion/ -q -p no:cacheprovider`; interfaz: `verificacion/comprobar_interfaz*.py`.
- **Ejecutable:** `empaquetado/empaquetar.sh <modo>`. CI Windows: `ejecutables.yml` (`workflow_dispatch` con entradas `pruebas` y `comprobar`), artefactos `LadleWearDiagnosis-<versión>-windows-carpeta` y `-archivo`.
- **Reglas propias:** `float32` y unidades internas intactas; formatos Excel y JSON existentes; defectos heredados se corrigen de uno en uno.

## Slide-Gate-Wear-Model (SGW)

- **Ruta:** `/home/user/Slide-Gate-Wear-Model`. Bitácora: `BITACORA.md`, entrada nueva arriba, «D de mes · vX.Y: título».
- **Pendientes:** lista numerada de `CLAUDE.md` (no hay `docs/pendientes.md`).
- **Versión:** `desgaste_vd/__init__.py`; la versión nueva se entrega sin sobrescribir la anterior; README «Qué cambia en la v…».
- **Pruebas:** lista en `CLAUDE.md` («Cómo se ejecuta y se comprueba»): `verificacion/test_equivalencia.py` (debe pasar con todo cambio en `modelo.py`), `prueba_*.py` (las de ventana con `xvfb-run -a`), `python ejecutar.py --comprobar`.
- **Ejecutable:** `python empaquetado/construir.py [--interfaz qt|tk|site]`. CI Windows: `ejecutable-windows.yml` (sólo `workflow_dispatch`), artefacto `Slide-Gate-Wear-Windows`.
- **Sólo lectura / generados:** `datos/coeficientes.xlsx` sale de `datos/construir_catalogo.py`; `04 - Código/` es copia de la carpeta del proyecto; documentos por `docs/avisos/construir_lista_avisos.py`, `capacitacion/construir_presentacion.py` y `capturas.py`, `msr/construir_documento.py`.

## Modelo-1D-TT (Fenix)

- **Ruta:** `/home/user/Modelo-1D-TT`. Bitácora: `docs/bitacora-fenix.md` (índice de versiones y entradas), más el `diseno.md` de la vía y el `CLAUDE.md`.
- **Versión en curso:** vía C `proyectos/Fenix/Fenix v1.1/`; vía S `proyectos/Site/Fenix Site v0.1/`. Versión en `modelo_termico/__init__.py` (`NOMBRE`, `VIA`, `__version__`); carpeta y nombre mostrado deben coincidir.
- **Pruebas:** `verificacion/prueba_*.py` dentro de la carpeta de la versión en curso (`python verificacion/prueba_capas_v11.py`, etc.); arnés: `python3 plantillas/arnes_equivalencia.py`. Sin CI.
- **Ejecutable:** `empaquetado/construir.py` dentro de la carpeta de la versión (`dist/Fenix/`, `dist/Fenix-Qt/`). Windows: flujo `.github/workflows/ejecutable-windows.yml` (`workflow_dispatch`, entradas `carpeta` e `interfaz`: ambas|ctk|qt; artefacto `Fenix-<versión>-windows-<interfaz>`). Disponible para lanzar cuando está en la rama por defecto.
- **Sólo lectura:** las versiones archivadas, `proyectos/Archivo/`, `terceros/` (si algo de CustomTkinter falla, se arregla en `modelo_termico/controles.py`).
- **Generados:** documentos Word por `docs/word/fuente/*.py` y `estudios/*/`.
- **Regla de Defender:** un `.exe` recién construido puede no abrir en el equipo de planta (`docs/ejecutable-bloqueado-por-defender.md`).

## Reglas comunes

- Todo documento sigue `docs/estilo-de-documentos.md` (secciones 9 y 10 incluidas; Word nuevo con `docs/plantillas/`) y se entrega con la lista de la sección 8.
- No se incluyen cachés, credenciales, entornos ni reportes generados en commits (en LWD-EAF y Modelo-Vaciado las figuras de `docs/figuras/` sí se versionan).
- Las decisiones abiertas son del usuario; no se cierran por iniciativa propia. No se cambian versiones ni visibilidad sin que se pida.
- Pie de commit y PR: el que indique el recordatorio de atribución de la sesión.
