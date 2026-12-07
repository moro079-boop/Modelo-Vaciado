# Propuesta de interfaz «Estudio»

Este documento describe la interfaz «Estudio», una propuesta de ventana para TapFlow que da el mayor espacio a las gráficas, con
una organización tomada de las aplicaciones de oficina (cinta de comandos, pestañas de hoja, barra de estado) y de las de diseño
(paneles acoplados, riel de herramientas, rótulos que se arrastran), en tema oscuro y claro. Funciona con los mismos cálculos y
las mismas páginas que la ventana de siempre, que sigue siendo la que abre por omisión.

## 1. Organización de la ventana

La ventana se ordena alrededor de un lienzo central, que ocupa cerca de dos tercios de la pantalla a 1 440 × 880.

- **Cinta:** pestañas Inicio, Análisis, Vista y Ayuda. Cada pestaña agrupa los comandos por tarea, con botones grandes para los
  frecuentes (Calcular, Abrir, Guardar, las tres vistas) y columnas de botones pequeños para los demás (Excel, PDF, CSV, Copiar
  resumen, Restablecer). Un doble clic en una pestaña, o Ctrl+F1, la pliega y devuelve su altura al lienzo.
- **Búsqueda de comandos:** a la derecha de las pestañas; Ctrl+K lleva a ella y completa el nombre de cualquier comando.
- **Lectura:** una sola línea bajo la cinta con la vista activa y las cuatro cifras del resultado (tiempo de vaciado, caudal
  medio, acero vaciado y la solución de Torricelli o el ángulo final). El tiempo va en el color de acento y pasa a gris si los
  datos cambiaron sin recalcular. La insignia «PRELIMINAR» lleva en su ayuda la advertencia de los resultados.
- **Riel de vistas:** a la izquierda, tres botones con icono y nombre corto: Horno → olla, Horno 3D y Olla → distribuidor
  (Ctrl+1, Ctrl+2 y Ctrl+3).
- **Lienzo:** las gráficas de la vista, sin marcos, con una barra mínima (vista inicial, desplazar, ampliar, guardar) y sus
  pestañas abajo, como las hojas de un libro de cálculo: Vaciado, Esquema, Sensibilidad y Comparar (y, en la vista 3D, Colada,
  Corte, Límites, Comparar y Mapas).
- **Paneles acoplados:** a la derecha, «Propiedades» (los datos) y «Resultado» (la tabla y los avisos). Se redimensionan, se
  mueven a otro borde, se desacoplan como ventanas o se cierran; «Vista → Restablecer» los devuelve a su sitio.
- **Barra de estado:** la ayuda del comando bajo el puntero, el tema activo (un clic lo cambia) y la versión.

## 2. Datos sin tarjetas

El panel «Propiedades» no usa tarjetas ni textos descriptivos. Los datos se agrupan en secciones planas, separadas por una línea,
que se pliegan con un clic en su título.

- **Rótulos cortos:** «Altura metalostática», «Talón», «C_d», «Caída»; el rótulo completo y la procedencia del dato están en la
  ayuda emergente.
- **Estado del dato:** una sola marca de color junto al rótulo (● cota del plano, ◇ cálculo del proveedor, ■ supuesto, ▼ heredado
  sin verificar, ◐ dato del usuario). Antes ocupaba una línea de texto bajo cada campo.
- **Rótulos que se arrastran:** arrastrar el rótulo a izquierda o derecha cambia el valor un paso cada 4 px (con Mayúsculas, diez
  pasos; con Ctrl, un décimo). Como el cálculo directo se actualiza solo, las gráficas siguen al arrastre.

## 3. Temas

Los dos temas comparten el azul de TapFlow como acento y el ámbar como color del acero.

| Tema | Cromo y paneles | Lienzo | Uso previsto |
|---|---|---|---|
| Oscuro | Gris carbón (#1B1B1D a #2C2C30) | #1A1A1C | Salas de control y sesiones largas |
| Claro | Gris perla y cinta blanca (#E9E9EB, #FAFAFA) | Blanco | Oficina, capturas e informes |

En los dos, la primera serie de cada gráfica va en el color de acento, los ejes se abren por arriba y por la derecha y su trazo es
gris. El icono de TapFlow conserva su forma y toma los colores del tema. El tema se cambia en «Vista», en la barra de estado o con
Ctrl+Shift+T, y la ventana se reconstruye con los mismos datos, la misma vista y los paneles en su sitio.

## 4. Usuarios nuevos y experimentados

- **Usuario nuevo:** cada comando de la cinta tiene una ayuda ampliada (nombre, atajo y una frase de lo que hace) y la barra de
  estado repite esa frase; F1 abre una guía de tres pasos; los iconos llevan nombre.
- **Usuario experimentado:** atajos para todo lo frecuente, búsqueda de comandos, rótulos que se arrastran, cinta plegable y
  paneles que se reacomodan. La ventana recuerda el tema, el tamaño, la posición de los paneles, la cinta y la vista entre
  sesiones.

## 5. Capturas

Capturas sin pantalla, regeneradas con `python -m herramientas.capturas --estudio`:

| Vista | Oscuro | Claro |
|---|---|---|
| Horno → olla, Vaciado | [captura](figuras/estudio/oscuro_horno.png) | [captura](figuras/estudio/claro_horno.png) |
| Horno → olla, Esquema | [captura](figuras/estudio/oscuro_horno_esquema.png) | [captura](figuras/estudio/claro_horno_esquema.png) |
| Olla → distribuidor | [captura](figuras/estudio/oscuro_olla.png) | [captura](figuras/estudio/claro_olla.png) |
| Horno 3D | [captura](figuras/estudio/oscuro_horno3d.png) | [captura](figuras/estudio/claro_horno3d.png) |
| Cinta plegada, sin panel de resultado | [captura](figuras/estudio/oscuro_horno_cinta_plegada.png) | [captura](figuras/estudio/claro_horno_cinta_plegada.png) |
| Pestaña Análisis a 1 280 × 720 | [captura](figuras/estudio/oscuro_analisis_1280x720.png) | [captura](figuras/estudio/claro_analisis_1280x720.png) |

![Estudio, tema oscuro](figuras/estudio/oscuro_horno.png)

![Estudio, tema claro](figuras/estudio/claro_olla.png)

## 6. Software

La propuesta vive en `modelo_vaciado/estudio/` y reacomoda las páginas existentes sin duplicar su lógica.

| Módulo | Contenido |
|---|---|
| `estudio/ventana.py` | Ventana, riel, lectura, paneles, comandos, cambio de tema y sesión |
| `estudio/cinta.py` | Cinta de comandos: pestañas, grupos, botones grandes y pequeños, plegado |
| `estudio/temas.py` | Temas oscuro y claro y su hoja de estilo |
| `estudio/iconos.py` | Iconos de trazo fino dibujados con Qt y el icono de TapFlow en los colores del tema |

Uso:

```text
python vaciado.py --estudio                     interfaz «Estudio» (el último tema usado; oscuro la primera vez)
python vaciado.py --estudio --tema claro        con el tema claro
python vaciado.py --estudio escenario.json      con ese escenario
python vaciado.py --estudio --probar-ventana    comprobación de la interfaz y de las exportaciones
```

Las pruebas están en `verificacion/test_estudio.py`.
