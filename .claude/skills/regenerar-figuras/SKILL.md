---
name: regenerar-figuras
description: Regenera las figuras y los documentos generados de un repositorio (figuras de docs/figuras, libros de Excel, capturas, iconos, Word, guías) con su script de origen cuando cambian los datos de planta o el catálogo, nunca a mano, y muestra qué archivos cambiaron. Úsala tras modificar datos que alimentan figuras.
argument-hint: "[repositorio] [todo | figuras | documentos]"
---

# Regenerar figuras y documentos generados

Todo lo generado se rehace con su script y **nunca se edita a mano**. Mapa de scripts por repositorio: `.claude/skills/_comun/repos.md` (sección «Generados»).

1. **Detectar qué cambió.** `git diff --name-only origin/main...HEAD` y el árbol de trabajo: archivos de planta (`datos/plantas/`), catálogos, coeficientes, código de gráficas. Regenerar sólo lo que depende de eso, salvo que el usuario pida «todo».
2. **Ejecutar** el script del repositorio:
   - LWD-EAF: `python -m herramientas.figuras` (PNG y libros de `docs/figuras/`); `herramientas/figuras_plantas.py` si cambió una planta.
   - Modelo-Vaciado: `herramientas/capturas.py`, `herramientas/iconos.py`.
   - SGW: `docs/avisos/construir_lista_avisos.py` (lista de avisos y valores del catálogo); `capacitacion/capturas.py` y `construir_presentacion.py`; `msr/construir_documento.py`; el catálogo con `datos/construir_catalogo.py`.
   - Modelo-1D-TT: `docs/word/fuente/*.py` y los scripts de `estudios/*/` de la versión en curso.
   - Ladle-Wear-Diagnosis-: el script de `herramientas/` o de `docs/` que documente cada figura (`docs/figuras/`).
   Si falta un paquete (matplotlib, python-docx, python-pptx, LibreOffice), instalarlo sin tocar versiones del repositorio, o decir qué falta.
3. **Verificar.** `git status`/`git diff --stat` de lo generado; abrir las figuras nuevas (imagen) y comprobar que corresponden a los datos; si hay prueba de figuras (`test_figuras.py`), correrla.
4. **Documentos Word o PowerPoint:** después de regenerar, aplicar `estilo-documentos` sólo si cambió texto; la generación no cambia el contenido técnico.
5. Informar los archivos modificados y si se versionan (en LWD-EAF y Modelo-Vaciado `docs/figuras/` sí; reportes generados, no). El commit lo hace `cerrar-sesion`.
