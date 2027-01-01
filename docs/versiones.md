# Versiones

Este documento describe cómo se numeran las versiones de TapFlow y registra cada una.

## Esquema

La versión vive sólo en `modelo_vaciado/__init__.py` (`VERSION_MODELO`) y tiene la forma `MAYOR.MENOR.PARCHE-preliminar`.

- **Mayor:** cambia el significado de los resultados o se rompe la compatibilidad de los archivos de escenario.
- **Menor:** se agrega una capacidad (un escenario, un modelo, una vista) o cambia un resultado numérico.
- **Parche:** correcciones y mejoras que no mueven ningún resultado ni ningún formato.
- **Sufijo «preliminar»:** se mantiene mientras ningún parámetro hidráulico esté validado con tiempos de vaciado medidos.

La versión se sube con cada cambio que lo amerite según este esquema (decisión del usuario del 2026-11-24).

## Registro

| Versión | Cambio | Contenido |
|---|---|---|
| 0.1.0-preliminar | EAF-065 a EAF-069 (LWD-EAF), MV-001 | Modelo del horno con cavidad 3D, olla, válvula, distribuidor, moldes y secuencia; trasladado a este repositorio |
| 0.2.0-preliminar | MV-002 a MV-005 | Cálculo directo con las variables del usuario; dos escenarios (horno → olla y olla → distribuidor); formato de escenario `modelo_vaciado.escenario/1`; programa TapFlow con su diseño, icono y optimizaciones de la ventana |
| 0.3.0-preliminar | MV-008 | Interfaz «Estudio» (propuesta), con tema oscuro y claro, junto a la ventana de siempre |
| 0.4.0-preliminar | MV-010 | Vista 3D del horno con la animación del vaciado; recálculo automático de la vista con la cavidad 3D |
| 0.5.0-preliminar | MV-011 | Vista 3D de la olla y del distribuidor, con la animación del vaciado |
| 0.6.0-preliminar | MV-014 | Ventana «Estudio» simplificada: barra de herramientas y menú en lugar de la cinta, una sola línea de tiempo, tendencias y animación del horno simplificado |
