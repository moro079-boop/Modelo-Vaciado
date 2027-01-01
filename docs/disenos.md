# Diseño de la ventana, icono y nombre

Este documento resume el diseño de la ventana de TapFlow, su icono y su nombre, y conserva como historial los diseños anteriores.

## 1. Ventana

La ventana es «Estudio»: barra de herramientas vertical, datos a la izquierda, el vaciado al centro con su línea de tiempo y el
resultado a la derecha, con tema oscuro (el de la primera vez) y claro. Se describe en [interfaz.md](interfaz.md).

![TapFlow, tema oscuro](figuras/estudio/oscuro_horno.png)

## 2. Icono

El icono es un reloj de arena con acero fundido, que representa el tiempo de vaciado. Se dibuja con Qt, sin imágenes de terceros:
el del ejecutable con `python -m herramientas.iconos` (fondo de tinta oscura, marco claro, tapas en azul y acero en ámbar) y el de
la ventana con la misma geometría y los colores del tema activo. Está en `modelo_vaciado/interfaz/recursos/icono.png` (256 px) e
`icono.ico` (16 a 256 px, el del ejecutable).

![Icono de TapFlow](figuras/icono.png)

## 3. Nombre

El programa se llama **TapFlow**: *tap* es el vaciado del horno por la piquera y *flow*, el flujo que el programa integra. Es el
nombre de la ventana y del ejecutable; el repositorio
(Modelo-Vaciado) y el paquete de Python (`modelo_vaciado`) conservan los suyos.

## 4. Historial: ventana con cinta

Entre las versiones 0.3.0 y 0.5.0, «Estudio» tuvo una cinta de comandos con cuatro pestañas, un riel con tres vistas, una línea de
cifras y las pestañas de cada vista bajo las gráficas. La versión 0.6.0 retiró lo que aparecía repetido
([interfaz.md](interfaz.md) §7). Su código está en el commit `3d89131` y sus capturas, en `docs/historial/ventana-cinta/`
([horno](historial/ventana-cinta/oscuro_horno.png), [horno 3D](historial/ventana-cinta/oscuro_horno3d.png),
[olla](historial/ventana-cinta/oscuro_olla_3d.png), [análisis a 1 280 × 720](historial/ventana-cinta/claro_analisis_1280x720.png)).

## 5. Historial: ventana de tablero

Entre las versiones 0.2.0 y 0.3.0 la ventana fue un tablero: cabecera oscura con la marca y los dos escenarios como pasos, cuatro
indicadores grandes y, debajo, cada página con sus datos en tarjetas, las gráficas y el resultado. Su código está en la rama
`archivo/ventana-tablero` (commit `e7ff772`), que no se desarrolla; las capturas, en `docs/historial/ventana-tablero/`
([horno](historial/ventana-tablero/horno_1440x880.png), [olla](historial/ventana-tablero/olla_1440x880.png),
[cavidad 3D](historial/ventana-tablero/horno_cavidad_3d_1440x880.png)).

## 6. Historial: primera propuesta

La primera propuesta tenía cuatro diseños (Magnesita, heredado de LWD-EAF; Colada, oscuro con navegación lateral; Plano,
técnico con pestañas; y Turno, de alto contraste con tablero), cuatro iconos (Chorro, Torricelli, Reloj y Piquera) y seis opciones
de nombre (Modelo-Vaciado, Torricelli, Caudal, VaciaT, Colada-T y Piquera); de ellas se eligió primero VaciaT, que se
sustituyó por TapFlow antes de publicar la versión 0.2.0-preliminar. El código de esa propuesta, con el selector de diseño,
está en la rama `archivo/disenos-iniciales` (commit `f78fadf`), que no se desarrolla. Las capturas y la lámina de iconos se
conservan en `docs/historial/disenos-iniciales/`:

| Diseño | Horno (EAF) → olla | Olla → distribuidor |
|---|---|---|
| Magnesita | [captura](historial/disenos-iniciales/magnesita_horno.png) | [captura](historial/disenos-iniciales/magnesita_olla.png) |
| Colada | [captura](historial/disenos-iniciales/colada_horno.png) | [captura](historial/disenos-iniciales/colada_olla.png) |
| Plano | [captura](historial/disenos-iniciales/plano_horno.png) | [captura](historial/disenos-iniciales/plano_olla.png) |
| Turno | [captura](historial/disenos-iniciales/turno_horno.png) | [captura](historial/disenos-iniciales/turno_olla.png) |

Iconos: [lámina](historial/disenos-iniciales/iconos.png).
