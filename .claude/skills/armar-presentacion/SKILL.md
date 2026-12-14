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
- **Nivel técnico:** ejecutivo (resultados y decisiones), técnico (método y cifras) o especialista (ver «Nivel especialista» más abajo).
- **Tono:** formal, divulgativo o comercial. Por defecto, formal e impersonal, como el estilo de documentos.
- **Densidad de texto:** baja (hasta 3 viñetas de 12 palabras), media (5 de 18) o alta (7 de 26).
- **Otras:** idioma, audiencia, notas del orador, agenda, apéndice, uso de figuras del repositorio, cierre con decisiones o próximos pasos, **cronología de acciones y cambios** (con fechas aproximadas y en orden), **fotos** de equipo o piezas (con marcos si no existen), **secciones temáticas nuevas** y **qué información, apoyo o señales ayudarían** al proyecto.

## 2. Contenido

1. Leer `README.md`, `docs/siguiente-sesion.md`, `docs/pendientes.md` y los documentos del tema. **No inventar** cifras, fechas, mediciones ni validaciones: cada dato lleva su procedencia y estado (supuesto, preliminar, medido, heredado). Lo preliminar se marca como tal en la diapositiva.
2. Reutilizar figuras ya generadas (`docs/figuras/`); no editarlas. Gráficas nuevas, nativas (`barras`, `barras_h`, `lineas`, `pastel`, `apiladas`) con datos del repositorio.
3. Redactar el texto con el estilo de `docs/estilo-de-documentos.md`: impersonal, sin rayas largas, términos unificados, sin referencias al usuario ni notas de gestión.
4. Estructura sugerida: portada, agenda (si hay más de 8 diapositivas), contexto, método, resultados, limitaciones y pendientes, cierre. Una idea por diapositiva.

## 3. Construcción

1. Escribir la especificación JSON (tipos: portada, agenda, seccion, enunciado, texto_imagen, texto_grafico, tarjetas, tabla, indicadores, figura, cierre, **linea_tiempo, fotos, proceso, comparacion, ecuaciones**; ver `ejemplo.json`).
2. `python .claude/skills/armar-presentacion/construir_presentacion.py spec.json salida.pptx` (requiere `python-pptx`; el constructor avisa cuando una diapositiva supera la densidad elegida, cuando hay tres del mismo tipo seguidas o un tipo ocupa más del 30 %, y cuando un valor de «indicadores» o un título de «proceso» es demasiado largo).
3. Convertir a PDF e imágenes (`soffice --headless --convert-to pdf`, `pdftoppm -r 50 -png`) y revisar cada diapositiva: texto cortado, figuras recortadas, desbordes. Corregir y repetir.

## 4. Entrega

Entregar el `.pptx` con `SendUserFile` (`display: attach`) y una lista breve: parámetros usados, fuentes de cada dato, datos preliminares o supuestos, diapositivas que conviene revisar y lo que no se pudo verificar (la revisión visual se hizo con LibreOffice, no con PowerPoint). No guardar el `.pptx` en el repositorio salvo que se pida.

## 5. Tipos nuevos y reglas de variedad (aprendidos al rehacer la presentación de SGW, aplicables a cualquier tema)

La primera versión de una presentación salía como copias de una misma diapositiva con otro texto (tarjetas, tablas e indicadores). Para evitarlo:

- **Tipos nuevos del constructor:**
  - `linea_tiempo`: hasta 7 hitos `[fecha, título, texto]` sobre una línea, alternando arriba y abajo. Para cronologías («qué se hizo desde agosto»); marcar «aprox.» las fechas sin registro.
  - `fotos`: 2 a 4 marcos con pie, con columna de viñetas opcional. Si `imagen` no existe, el marco queda punteado con «ESPACIO PARA FOTO» y la indicación de qué foto colocar (`indicacion`). Nunca inventar ni sustituir fotos por esquemas. Con fotos verticales, `alto` sube el marco.
  - `proceso`: 3 a 5 chevrones con texto debajo, para flujos, cadenas de causas y rutas. Con cinco pasos, títulos de 14 caracteres o menos.
  - `comparacion`: dos columnas con encabezado de color («lo que existe / lo que falta», «modelo actual / necesidad»).
  - `seccion` con `numero` y `descripcion`: divisor con número grande y una línea de qué trae la sección.
- **Variedad:** alternar tipos; no más de dos diapositivas seguidas del mismo (salvo tablas del apéndice); ninguna familia por encima del 30 %. Alternar texto con figura grande (`figura`), `enunciado` de una frase como pausa antes de una sección densa y `indicadores` para cifras sueltas.
- **Esquemas propios:** cuando falte un esquema para una idea, dibujarlo (matplotlib, estilo de libro de ingeniería: trazo fino, color sólo donde informa) y rotularlo «esquemático, sin escala». Revisar que las figuras heredadas no lleven cifras de versiones anteriores (límites, bandas) antes de reutilizarlas.
- **Fotos y estudios pendientes:** si el usuario dice que existen fotos pero no están en el repositorio, dejar el marco y avisarlo en la nota de la diapositiva y en la entrega.
- **Cronologías:** sacar las fechas de la bitácora y del historial de git; lo anterior al primer registro se marca aproximado y se dice de dónde se infiere.
- **Información y apoyo útiles al proyecto:** incluir una sección o tabla de «qué ayudaría» (señales en tiempo real, estudios de piezas, registros, capacitación), cada fila con para qué sirve y su estado (por solicitar, pendiente, disponible).
- **Gráficas:** el eje de barras parte de cero (el constructor lo fija); con diferencias pequeñas, decirlo en el texto, no exagerarlas con el eje.
- **Indicadores:** valor corto (hasta 8 caracteres) con la unidad en la etiqueta; «21×» y no «21 veces».
- **Revisión visual:** montar las diapositivas en una rejilla (`PIL`) y revisarlas todas; buscar tarjetas que se solapan, títulos partidos y figuras diminutas. Las figuras anchas van en `figura`, no en `texto_imagen`.
- **Material que envía el usuario (otra presentación, fotos, capturas):** extraer sus imágenes con `python-pptx` en una carpeta aparte (`python -I`), verlas y reutilizar sólo las vigentes. Las gráficas o capturas con cifras de versiones anteriores no se copian: se regeneran con los datos actuales del repositorio o se usan con un pie que diga a qué versión corresponden. Sus textos útiles (problemática, impacto) se adaptan al estilo de documentos.

## 6. Nivel especialista

Con el nivel «especialista» la presentación se arma así, salvo que el usuario pida expresamente otra cosa para esa ocasión (por ejemplo, quitar las verificaciones o el código):

- **Objetivos:** diapositiva propia con los objetivos principales del proyecto o de sus etapas (por ejemplo, un `proceso`).
- **Ecuaciones:** el eje técnico. Las principales ecuaciones del modelo, una idea por diapositiva y con el tipo `ecuaciones` (ecuaciones grandes arriba, hasta tres viñetas debajo): ecuación gobernante, discretización o método de solución, fronteras y condiciones, correlaciones o submodelos, y criterios de salida o de decisión. Cada símbolo se explica en el texto o en las notas, con sus unidades.
- **Alcance y limitaciones:** una diapositiva `comparacion` (qué cubre / qué no cubre el modelo), con las limitaciones tomadas de los documentos vigentes del repositorio. Si una limitación viene de una versión anterior y no se pudo confirmar, decirlo en las notas y en la entrega.
- **Verificación y validación:** qué se verificó (equivalencia, comparación con soluciones cerradas, pruebas) y qué no está validado, con los datos de planta o de campo que faltan y su estado (supuesto, preliminar, medido).
- **Software:** estructura del código y de los módulos, esquemas numéricos, rendimiento y lo que se mide (tiempos, errores), con identificadores de código en fuente monoespaciada sólo en esta sección.
- **Cifras con procedencia:** densidad alta (hasta 7 viñetas de 26 palabras), cada cifra con su fuente y estado en las notas.

Las ecuaciones se escriben en LaTeX de `mathtext` de matplotlib (`\dfrac`, subíndices, letras griegas; sin `\tfrac`). Un valor de partida, como una potencia o un coeficiente supuesto, se marca como tal en la diapositiva o en sus notas.
