# Interfaz de TapFlow: «Estudio»

Este documento describe la ventana de TapFlow, «Estudio»: su organización, los datos, los temas, los atajos y el software. El
vaciado ocupa el centro; los datos quedan a la izquierda y el resultado, a la derecha. Tiene tema oscuro, con el que abre la
primera vez, y tema claro.

![Horno con cavidad 3D](figuras/estudio/oscuro_horno3d.png)

## 1. Criterio de diseño

La ventana sigue dos reglas, comunes con la del simulador de desgaste de la SEN:

- **Un botón por comando:** cada comando tiene un solo botón en pantalla. El menú es la lista completa de comandos, con sus atajos.
- **Un lugar por cifra:** el tiempo, el caudal medio y el acero vaciado se leen en la cabecera; los valores de un instante, en las
  tendencias; lo demás, en el detalle del resultado.

## 2. Organización de la ventana

| Zona | Contenido |
|---|---|
| Menú | Archivo, Cálculo, Ver y Ayuda |
| Barra de herramientas | Qué se vacía (Horno u Olla), qué se mira (Vaciado, Análisis o Comparar) y archivos (Abrir, Guardar y Exportar) |
| Datos | La forma del horno (Simplificado o Cavidad 3D) y las secciones del escenario |
| Cabecera | Nombre del escenario, que se edita ahí, y las tres cifras del resultado |
| Franja de aviso | El motivo, cuando el cálculo avisa de algo o no se puede hacer; si no, no aparece |
| Dibujo | 3D, corte o esquema, y gráficas con ejes; se elige con el selector de arriba |
| Línea de tiempo | Volver al inicio, reproducir, deslizador, reloj y velocidad |
| Resultado | Tendencias con su valor en el instante mostrado y detalle del cálculo |

- **Vaciado:** el dibujo, las tendencias y el reloj muestran siempre el mismo instante. Un clic sobre una tendencia también lleva a
  él. En «Gráficas» se ven las series con sus ejes, y las tendencias se ocultan porque son las mismas curvas.
- **Análisis:** la sensibilidad al diámetro y al coeficiente de descarga o, con la cavidad 3D, los límites del panel y los mapas. Se
  calculan al abrirlos y cuando cambia un dato con ellos a la vista.
- **Comparar:** reúne en las mismas gráficas los escenarios que se añaden.
- **Insignia «PRELIMINAR»:** lleva en su ayuda la advertencia de los resultados.

Los paneles «Datos» y «Resultado» se redimensionan, se mueven a otro borde, se desacoplan como ventanas y se ocultan con F7 y F8;
«Ver → Restablecer los paneles» los devuelve a su sitio.

## 3. Datos

- **Secciones que se pliegan:** un clic en el título pliega la sección; plegada, enseña sus primeros valores. La hidráulica y el
  distribuidor de la olla, y el desgaste del horno, abren plegados.
- **Sólo los datos que se usan:** los que no corresponden al modelo elegido no se muestran (por ejemplo, la rugosidad cuando el
  modelo es el coeficiente de descarga).
- **Estado del dato:** una marca de color junto al rótulo (● cota del plano, ◇ cálculo del proveedor, ■ supuesto, ▼ heredado sin
  verificar, ◐ dato del usuario). El rótulo completo y la procedencia están en la ayuda emergente. Los datos del horno con cavidad
  3D no llevan marca.
- **Rótulos que se arrastran:** arrastrar el rótulo a izquierda o derecha cambia el valor un paso cada 4 px (con Mayúsculas, diez
  pasos; con Ctrl, un décimo).
- **Rueda del ratón:** desplaza el panel; sólo cambia un valor cuando el campo tiene el foco.

El resultado se recalcula solo: 250 ms después del último cambio en el cálculo directo y 700 ms con la cavidad 3D. Mientras tanto, el
tiempo de vaciado se muestra en gris.

## 4. Temas

Los dos temas comparten el azul de TapFlow como acento de los controles y el ámbar como color del acero y del tiempo de vaciado.

| Tema | Marco y paneles | Centro | Uso previsto |
|---|---|---|---|
| Oscuro (por omisión) | Gris carbón (#1B1C1F y #232529) | #2A2C30 | Salas de control y sesiones largas |
| Claro | Gris perla (#E9E9EB y #F5F5F6) | Blanco | Oficina, capturas e informes |

El tema se cambia en «Ver → Tema claro» o con Ctrl+Shift+T. La ventana se reconstruye con los mismos datos de las tres vistas, la
misma comparación y los paneles en su sitio.

## 5. Atajos

| Atajo | Comando |
|---|---|
| Ctrl+1, Ctrl+2, Ctrl+3 | Horno simplificado, horno con cavidad 3D y olla → distribuidor |
| F2, F3, F4 | Vaciado, análisis y comparar |
| Espacio, Inicio | Reproducir o pausar, volver al inicio |
| F5 | Calcular sin esperar al recálculo automático |
| Ctrl+D | Añadir a la comparación |
| Ctrl+O, Ctrl+S | Abrir y guardar un escenario |
| Ctrl+E, Ctrl+P, Ctrl+Shift+C | Excel, PDF y copiar el resumen |
| F7, F8 | Mostrar u ocultar «Datos» y «Resultado» |
| Ctrl+Shift+T, F1, Ctrl+Q | Tema, guía rápida y salir |

Al abrir un archivo, la ventana pasa a la vista que le corresponde. La ventana recuerda entre sesiones su tamaño, sus paneles, la
vista y el tema.

## 6. Dibujos del vaciado

Los dibujos en 3D se cortan por un plano vertical (la mitad trasera, con la cara del corte) para que se vea el acero por dentro. Son
representativos: el cálculo usa la geometría completa; el dibujo, una forma simplificada.

- **Horno con cavidad 3D:** la cavidad de la planta, con la mitad trasera de la pared en malla translúcida, el contorno del corte, el
  baño con su superficie libre, la piquera, el chorro y una olla esquemática que se llena. El horno bascula con el ángulo del
  cálculo. El dibujo supone la cavidad simétrica respecto del eje.
- **Horno simplificado:** el recipiente equivalente a escala, el chorro y una olla esquemática que se llena con la fracción del acero
  que ya salió.
- **Olla y distribuidor:** la olla como sólido de revolución, con el radio del círculo de la misma área que la superficie libre a
  cada altura; debajo, la válvula y el tubo largo, de largo igual a la caída del cálculo, que entra en el distribuidor (prisma con
  paredes en talud, con las medidas del escenario). El nivel del distribuidor es el del cálculo cuando se llena, el de operación
  cuando está a nivel constante y uno bajo la salida del tubo con el chorro libre.
- **Animación:** recorre el resultado del cálculo en el tiempo; el grosor del chorro sigue al caudal. Se reproduce de × 10 a × 600 del
  tiempo real (el horno empieza en × 30 y la olla en × 300). El 3D se gira arrastrando con el ratón.
- **Imagen:** «Exportar → Imagen de lo que se ve» guarda el dibujo o la gráfica en pantalla como PNG.

## 7. Elementos retirados por repetidos

| Elemento de la ventana anterior | Dónde queda su función |
|---|---|
| Cinta de comandos y sus cuatro pestañas | Barra de herramientas y menú |
| Vistas en la cinta y en el riel | Barra de herramientas, una sola vez |
| Horno → olla y Horno 3D como vistas separadas | Un solo botón «Horno»; la forma se elige arriba de los datos |
| Quince pestañas bajo las gráficas | Tres hojas comunes (Vaciado, Análisis y Comparar) y el selector de dibujo |
| Botón grande «Calcular» | Recálculo automático, F5 y menú |
| Botones de sensibilidad en la cinta y en su pestaña | Se calcula al abrir «Análisis» |
| Controles de animación en la cinta y en la vista 3D; deslizadores del corte y del esquema | Una sola línea de tiempo |
| Encabezado del panel «Resultado» y caudal medio de su tabla | Cabecera |
| Solución de Torricelli en la línea de cifras | Detalle del resultado |
| Búsqueda de comandos (Ctrl+K) | Menú, con todos los comandos |
| Botón del tema en la barra de estado | Menú «Ver» y su atajo |
| Flechas de los campos numéricos | Teclado y rótulos que se arrastran |

## 8. Capturas

Capturas sin pantalla, regeneradas con `python -m herramientas.capturas`:

| Vista | Oscuro | Claro |
|---|---|---|
| Horno simplificado | [captura](figuras/estudio/oscuro_horno.png) | [captura](figuras/estudio/claro_horno.png) |
| Horno con cavidad 3D | [captura](figuras/estudio/oscuro_horno3d.png) | [captura](figuras/estudio/claro_horno3d.png) |
| Horno con cavidad 3D, corte | [captura](figuras/estudio/oscuro_horno3d_corte.png) | [captura](figuras/estudio/claro_horno3d_corte.png) |
| Horno con cavidad 3D, gráficas | [captura](figuras/estudio/oscuro_horno3d_graficas.png) | [captura](figuras/estudio/claro_horno3d_graficas.png) |
| Horno con cavidad 3D a 1 280 × 720 | [captura](figuras/estudio/oscuro_horno3d_1280x720.png) | [captura](figuras/estudio/claro_horno3d_1280x720.png) |
| Olla → distribuidor | [captura](figuras/estudio/oscuro_olla.png) | [captura](figuras/estudio/claro_olla.png) |
| Análisis del horno simplificado | [captura](figuras/estudio/oscuro_horno_analisis.png) | [captura](figuras/estudio/claro_horno_analisis.png) |
| Comparación de dos diámetros | [captura](figuras/estudio/oscuro_horno_comparar.png) | [captura](figuras/estudio/claro_horno_comparar.png) |

![Olla y distribuidor, tema claro](figuras/estudio/claro_olla.png)

## 9. Software

La ventana vive en `modelo_vaciado/estudio/` y reparte las partes de las páginas de cálculo sin duplicar su lógica.

| Módulo | Contenido |
|---|---|
| `estudio/ventana.py` | Ventana, comandos, menú, barra de herramientas, paneles, cambio de tema y sesión |
| `estudio/piezas.py` | Selector de dibujo, secciones que se pliegan, tendencias y línea de tiempo |
| `estudio/temas.py` | Temas oscuro y claro y su hoja de estilo |
| `estudio/iconos.py` | Iconos de trazo fino dibujados con Qt y el icono de TapFlow en los colores del tema |
| `ventana_3d.py` | Reproductor (el instante que se muestra y su animación) y vista 3D |
| `vista3d.py`, `vista3d_olla.py` | Escenas en 3D del horno y de la olla, con Matplotlib y sin Qt |

Uso:

```text
python vaciado.py                       ventana (el último tema usado; oscuro la primera vez)
python vaciado.py --tema claro          con el tema claro
python vaciado.py escenario.json        con ese escenario
python vaciado.py --probar-ventana      comprobación de la ventana y de las exportaciones
```

Las pruebas están en `verificacion/test_estudio.py` y `verificacion/test_vista3d.py`; comprueban, entre otras cosas, que ningún
comando tiene dos botones y que todos están en el menú.
