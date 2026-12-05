# Plantillas de documentos

Plantilla de los documentos de Word de los cinco proyectos. Las reglas de formato están en la sección 9 de
`docs/estilo-de-documentos.md`.

## Contenido

- `plantilla-documento.docx`: documento vacío con los estilos, la cabecera (logotipo y «Mes Año / Área»), el pie con
  número de página y la numeración de viñetas del documento de integración de Fenix v0.95.
- `plantilla_word.py`: módulo que escribe contenido con esa plantilla (portada, índice, secciones numeradas, párrafos,
  listas, tablas, figuras, ecuaciones y referencias). Numera secciones, tablas y figuras de forma automática.
- `ejemplo_documento.py`: ejemplo mínimo que genera `ejemplo.docx` (no se versiona).

## Uso

```bash
python docs/plantillas/ejemplo_documento.py
```

Requiere `python-docx`. En un script propio:

```python
import sys
sys.path.insert(0, "docs/plantillas")
from plantilla_word import Documento
```

## Notas

- El índice es un campo de Word. Al abrir el archivo, Word pide actualizar los campos; si no, «Actualizar campo»
  sobre el índice llena títulos y páginas. LibreOffice no lo llena al convertir a PDF.
- Las ecuaciones se insertan como fragmentos OMML (`Documento.ecuacion`); las de Word se pueden copiar de un
  documento existente.
- La plantilla se obtuvo del documento de integración con el contenido retirado, sin las etiquetas de sensibilidad ni
  los identificadores de SharePoint del original. Si cambia el diseño, se regenera desde el documento de referencia y se
  sincroniza en los cinco repositorios (`sincronizar-estilo`).
