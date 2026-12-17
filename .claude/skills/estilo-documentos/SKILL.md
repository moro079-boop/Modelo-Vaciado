---
name: estilo-documentos
description: Redacta o corrige un documento (Markdown, README, notas de docs/, Word) según docs/estilo-de-documentos.md y entrega la lista de cambios de la sección 8. También aprende del autor: cuando se le envía un documento corregido por él, analiza los cambios y los incorpora como reglas nuevas al estilo, en los siete repositorios.
argument-hint: "[archivo] | aprender <original> <corregido>"
---

# Estilo de documentos

Fuente de verdad: `docs/estilo-de-documentos.md` (idéntico en los siete repositorios; secciones 1 a 8, la **sección 9, plantilla de Word**, la **sección 10, reglas aprendidas** y la **sección 11, enfoque en los modelos matemáticos**). Se lee completo, secciones 9 y 10 incluidas, **antes de escribir o editar cualquier documento**.

## Plantilla de Word

Un documento de Word **nuevo** se genera con `docs/plantillas/plantilla_word.py` y `plantilla-documento.docx` (sección 9; ejemplo en `docs/plantillas/ejemplo_documento.py`). Un documento existente se edita conservando su formato. Presentaciones: skill `armar-presentacion`.

## Modo 1: aplicar el estilo

1. Leer el estilo y el documento. Se edita el texto, no el contenido técnico: no cambiar cifras, ecuaciones, unidades, nombres de materiales ni referencias; no agregar información sin verificar.
2. Aplicar las secciones 1 a 7, la **sección 11 (enfoque en los modelos matemáticos, no en el software ni en las aplicaciones)** y las reglas aprendidas. Si el documento dedica espacio a interfaz, empaquetado, instalación o Windows, resumirlo en una sección breve y remitir al manual de uso; ampliar en cambio ecuaciones, procedimiento de cálculo con ejemplo numérico, figuras que expliquen las ecuaciones, verificación y límites. Los manuales de uso son la excepción y llevan una sección de fundamento matemático. Conservar superíndices, subíndices y ecuaciones; renumerar tablas, figuras y ecuaciones con sus referencias cruzadas; actualizar el índice.
3. Documentos Word (`.docx`): usar el skill `docx`, conservar estilos y formato. Si el Word se genera con un script (`docs/word/fuente/`, `construir_*.py`), se edita el **script** y se regenera, no el binario.
4. Bitácoras, `CHANGELOG`, `pendientes`, `CLAUDE.md` y `AGENTS.md`: mismo estilo, pero se **conserva el registro de decisiones** y de quién las tomó (excepción definitiva del 2026-11-18).
5. **Entrega (sección 8):** el documento editado y una lista breve con los cambios por categoría (2 o 3 ejemplos cada una), contenido retirado, ampliaciones añadidas, puntos técnicos dudosos dejados sin tocar y referencias cruzadas renumeradas.

## Modo 2: aprender de un documento corregido por el autor

Se activa cuando el usuario envía un documento ya corregido por él (con su original, o con control de cambios, o el historial de git).

1. **Obtener el par antes/después.** Dos archivos; o un `.docx` con control de cambios (leer `w:ins` y `w:del` del XML); o `git diff`/`git log -p` del archivo. Si sólo hay el corregido, pedir el original o comparar con la última versión del repositorio.
2. **Extraer los cambios** y clasificarlos: registro y redacción, terminología, estructura y títulos, formato, contenido retirado o reducido, ortografía. Descartar los cambios **técnicos** (cifras, datos, fórmulas): no son estilo.
3. **Inferir reglas.** Para cada patrón claro (se repite, o es evidentemente intencional): regla en una línea, en el formato de las secciones existentes, con un ejemplo **antes → después** tomado del documento. Si un cambio es ambiguo o contradice una regla vigente, preguntar en lugar de adivinar. No sobregeneralizar a partir de una sola aparición.
4. **Registrar** en la sección **«10. Reglas aprendidas de las correcciones del autor»** de `docs/estilo-de-documentos.md` (crearla antes de «Relación con las reglas de cada proyecto» si no existe), con fecha de `date` y el nombre del documento de origen. Una regla que contradice una de 1 a 9 se anota como excepción explícita; no se borra la anterior sin decisión del usuario.
5. **Propagar** a los siete repositorios con `sincronizar-estilo`.
6. **Informar** al usuario las reglas incorporadas, con su ejemplo, y las dudas que quedaron.
7. Aplicar las reglas nuevas al documento de origen si aún tiene casos sin corregir.
