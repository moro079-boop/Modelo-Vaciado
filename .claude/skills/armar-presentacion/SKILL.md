---
name: armar-presentacion
description: Arma una presentación de PowerPoint con la plantilla corporativa sobre el tema o proyecto indicado, con longitud, nivel técnico, tono, densidad de texto y otras opciones a elección del usuario. Toma el contenido de los documentos del repositorio sin inventar datos. Úsala cuando se pida una presentación.
disable-model-invocation: true
argument-hint: "<tema o proyecto> [longitud] [nivel] [tono] [densidad]"
---

# Armar una presentación

Plantilla: `.claude/skills/armar-presentacion/plantilla/plantilla-presentacion.pptx` (16:9, Arial, colores corporativos). Constructor: `construir_presentacion.py` (python-pptx). Ejemplo de especificación: `ejemplo.json`. Mapa de repositorios: `.claude/skills/_comun/repos.md`.

## 1. Parámetros

Tomar los que vengan en el mensaje; preguntar con `AskUserQuestion` sólo los que falten (agrupar en una pregunta):

- **Tema o proyecto** y repositorio de origen.
- **Longitud:** breve (5 a 8 diapositivas, unos 10 min), media (10 a 15, unos 25 min), larga (18 a 30, unos 45 min) o un número exacto. Referencia: unos 2 min por diapositiva de contenido.
- **Nivel técnico:** ejecutivo (resultados y decisiones), técnico (método y cifras) o especialista (ecuaciones, supuestos y límites).
- **Tono:** formal, divulgativo o comercial. Por defecto, formal e impersonal, como el estilo de documentos.
- **Densidad de texto:** baja (hasta 3 viñetas de 12 palabras), media (5 de 18) o alta (7 de 26).
- **Otras:** idioma, audiencia, notas del orador, agenda, apéndice, uso de figuras del repositorio, cierre con decisiones o próximos pasos.

## 2. Contenido

1. Leer `README.md`, `docs/siguiente-sesion.md`, `docs/pendientes.md` y los documentos del tema. **No inventar** cifras, fechas, mediciones ni validaciones: cada dato lleva su procedencia y estado (supuesto, preliminar, medido, heredado). Lo preliminar se marca como tal en la diapositiva.
2. Reutilizar figuras ya generadas (`docs/figuras/`); no editarlas. Gráficas nuevas, nativas (`barras`, `barras_h`, `lineas`, `pastel`, `apiladas`) con datos del repositorio.
3. Redactar el texto con el estilo de `docs/estilo-de-documentos.md`: impersonal, sin rayas largas, términos unificados, sin referencias al usuario ni notas de gestión.
4. Estructura sugerida: portada, agenda (si hay más de 8 diapositivas), contexto, método, resultados, limitaciones y pendientes, cierre. Una idea por diapositiva.

## 3. Construcción

1. Escribir la especificación JSON (tipos: portada, agenda, seccion, enunciado, texto_imagen, texto_grafico, tarjetas, tabla, indicadores, figura, cierre; ver `ejemplo.json`).
2. `python .claude/skills/armar-presentacion/construir_presentacion.py spec.json salida.pptx` (requiere `python-pptx`; el constructor avisa cuando una diapositiva supera la densidad elegida).
3. Convertir a PDF e imágenes (`soffice --headless --convert-to pdf`, `pdftoppm -r 50 -png`) y revisar cada diapositiva: texto cortado, figuras recortadas, desbordes. Corregir y repetir.

## 4. Entrega

Entregar el `.pptx` con `SendUserFile` (`display: attach`) y una lista breve: parámetros usados, fuentes de cada dato, datos preliminares o supuestos, diapositivas que conviene revisar y lo que no se pudo verificar (la revisión visual se hizo con LibreOffice, no con PowerPoint). No guardar el `.pptx` en el repositorio salvo que se pida.
