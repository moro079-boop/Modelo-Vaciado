# Documento de integración del proyecto

Documento técnico en Word de TapFlow, con el formato Ternium (A4, cabecera con logotipo) de `docs/plantillas/`.

- `TapFlow_documento_de_integracion.docx`: versión 0.2 del documento. Describe TapFlow 0.2.0-preliminar: objetivo y alcance, plan
  por fases, justificación, fundamentos, desarrollo y resultados, descripción del código y referencias.
- `generador/generar_documento.py`: contiene el texto y lo escribe con `docs/plantillas/plantilla_word.py`. Las capturas salen
  de `docs/figuras/` y, las de la ventana anterior, de `docs/historial/ventana-tablero/`.

## Regeneración

Requisitos: Python 3 con `python-docx`, `lxml` y Pillow.

```bash
python docs/documento-de-integracion/generador/generar_documento.py
```

Los campos (índice) se actualizan en Word con «Actualizar campo». Las ecuaciones son objetos de Word (OMML): LibreOffice sin el
componente Math no las dibuja.
