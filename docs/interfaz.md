# Interfaz de TapFlow: «Estudio»

Este documento describe la ventana de TapFlow, «Estudio», que da el mayor espacio a las gráficas con una organización tomada de
las aplicaciones de oficina (cinta de comandos, pestañas de hoja, barra de estado) y de las de diseño (paneles acoplados, riel de
herramientas, rótulos que se arrastran). Tiene tema oscuro, con el que abre la primera vez, y tema claro.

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
| Oscuro (por omisión) | Gris carbón (#1B1B1D a #2C2C30) | #1A1A1C | Salas de control y sesiones largas |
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

## 5. Vista 3D del horno

La vista «Horno 3D» abre en la pestaña «Vista 3D»: el horno de la planta en tres dimensiones y la animación de su vaciado.

- **Representación:** la cavidad se dibuja cortada por el plano del eje, con la mitad trasera de la pared en malla translúcida, el
  contorno del corte, el baño con su superficie libre y su cara en el corte, la piquera, el chorro y una olla esquemática. La
  cavidad del cálculo guarda el ancho por capa y por columna; el dibujo la supone simétrica respecto del eje. Por ello la vista es
  representativa: la forma exacta en planta la usa el cálculo, no el dibujo.
- **Animación:** recorre el resultado del cálculo en el tiempo. El baño baja con la masa, el horno bascula con el ángulo, el
  grosor del chorro sigue al caudal y la olla se llena con el acero vaciado. Se reproduce a × 10, × 30, × 60 o × 120 del tiempo
  real, se pausa con Espacio y el deslizador lleva a cualquier instante; la línea de la derecha da el tiempo, la masa, el ángulo y
  el caudal. Se gira arrastrando con el ratón.
- **Datos:** al cambiar un dato del panel «Propiedades» (tonelaje, diámetro, desgaste, forma de bascular…) la vista se recalcula
  sola 700 ms después del último cambio; la animación toma el resultado nuevo y vuelve al inicio, de modo que su duración y su
  tonelaje siguen a los datos. La cinta tiene los comandos «Reproducir» y «Al inicio» en la pestaña Análisis.

## 6. Capturas

Capturas sin pantalla, regeneradas con `python -m herramientas.capturas`:

| Vista | Oscuro | Claro |
|---|---|---|
| Horno → olla, Vaciado | [captura](figuras/estudio/oscuro_horno.png) | [captura](figuras/estudio/claro_horno.png) |
| Horno → olla, Esquema | [captura](figuras/estudio/oscuro_horno_esquema.png) | [captura](figuras/estudio/claro_horno_esquema.png) |
| Olla → distribuidor | [captura](figuras/estudio/oscuro_olla.png) | [captura](figuras/estudio/claro_olla.png) |
| Horno 3D, vista 3D a media colada | [captura](figuras/estudio/oscuro_horno3d.png) | [captura](figuras/estudio/claro_horno3d.png) |
| Horno 3D, series de la colada | [captura](figuras/estudio/oscuro_horno3d_colada.png) | [captura](figuras/estudio/claro_horno3d_colada.png) |
| Cinta plegada, sin panel de resultado | [captura](figuras/estudio/oscuro_horno_cinta_plegada.png) | [captura](figuras/estudio/claro_horno_cinta_plegada.png) |
| Pestaña Análisis a 1 280 × 720 | [captura](figuras/estudio/oscuro_analisis_1280x720.png) | [captura](figuras/estudio/claro_analisis_1280x720.png) |

![Estudio, tema oscuro](figuras/estudio/oscuro_horno.png)

![Estudio, tema claro](figuras/estudio/claro_olla.png)

## 7. Software

La ventana vive en `modelo_vaciado/estudio/` y reparte las partes de las páginas de cálculo sin duplicar su lógica.

| Módulo | Contenido |
|---|---|
| `estudio/ventana.py` | Ventana, riel, lectura, paneles, comandos, cambio de tema y sesión |
| `estudio/cinta.py` | Cinta de comandos: pestañas, grupos, botones grandes y pequeños, plegado |
| `estudio/temas.py` | Temas oscuro y claro y su hoja de estilo |
| `estudio/iconos.py` | Iconos de trazo fino dibujados con Qt y el icono de TapFlow en los colores del tema |
| `vista3d.py` | Malla del horno, superficie del baño, cara del corte y dibujo 3D con Matplotlib, sin Qt |
| `ventana_3d.py` | Pestaña «Vista 3D»: lienzo 3D, reproducción, velocidad y deslizador |

Uso:

```text
python vaciado.py                       ventana (el último tema usado; oscuro la primera vez)
python vaciado.py --tema claro          con el tema claro
python vaciado.py escenario.json        con ese escenario
python vaciado.py --probar-ventana      comprobación de la ventana y de las exportaciones
```

Las pruebas están en `verificacion/test_estudio.py` y `verificacion/test_vista3d.py`.
