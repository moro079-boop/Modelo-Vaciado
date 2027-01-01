"""Los dos temas de la interfaz «Estudio»: oscuro (marco gris carbón) y claro (marco gris perla). El azul de TapFlow es el acento
en ambos y el ámbar, el acero.

Cada tema completa los roles de ``interfaz.tema.PALETA`` (así los heredan los campos, las gráficas y los estados) y añade los
del marco: ``CROMO`` (menú, barra de herramientas y barra de estado), ``PANEL`` (paneles de datos y de resultado) y ``LIENZO``
(centro: cifras, dibujo y línea de tiempo).
"""

from __future__ import annotations

from ..interfaz import tema

_BASE = dict(tema.PALETA_TAPFLOW)

OSCURO = dict(
    CROMO="#1B1C1F", PANEL="#232529", LIENZO="#2A2C30", LINEA="#3A3D43", HOVER="#34373D",
    FONDO="#232529", SUPERFICIE="#2D3035", SUPERFICIE_2="#34373D", SUPERFICIE_3="#1F3354", BORDE="#43464D",
    TEXTO="#E8E8EA", TEXTO_2="#C2C2C8", TEXTO_3="#9A9AA2", ACENTO="#4C8DFF", ACENTO_SUAVE="#1F3354", SOBRE_ACENTO="#FFFFFF",
    ACENTO_OSCURO="#3A74DA", PELIGRO_SUAVE="#4A2422", ENFOQUE="#1B1C1F",
    ALARMA="#FF7A6E", CORRECTO="#5FD18F", AVISO="#F2C25B",
    ACERO_LIQUIDO="#F3A847", ACERO_TEXTO="#FFBF6B", SOBRE_ACERO="#1A1206", PAPEL="#2A2C30", TINTA="#E8E8EA", CORAZA="#C9CDD4",
    E_COTA="#E8E8EA", E_LEIDO="#5FD18F", E_ESCALA="#C2C2C8", E_DERIVADO="#9A9AA2", E_SUPUESTO="#F2C25B", E_HEREDADO="#9A9AA2",
    E_PENDIENTE="#FF7A6E", E_LWD="#4C8DFF", E_DECISION="#4C8DFF", E_USUARIO="#E8E8EA", E_MODIFICADO="#F2C25B",
    VERDE_TENUE="#2B4677", SERIE_2="#4FD1C5", SERIE_3="#FF8A4C", SERIE_5="#B794F4",
    RELOJ_FONDO="#0F1729", RELOJ_MARCO="#DCE6FA", RELOJ_TAPAS="#4C8DFF",
    FRANJA="#4A3320", SERIE_1="#4C8DFF", EJES="#6A6A72", EJES_ABIERTOS=True,
)
CLARO = dict(
    CROMO="#E9E9EB", PANEL="#F5F5F6", LIENZO="#FFFFFF", LINEA="#D9D9DD", HOVER="#DFE4EE",
    FONDO="#F5F5F6", SUPERFICIE="#FFFFFF", SUPERFICIE_2="#ECECEF", SUPERFICIE_3="#DCE6FA", BORDE="#CFCFD5",
    TEXTO="#1F1F23", TEXTO_2="#44444C", TEXTO_3="#5E5E68", ACENTO="#1D4ED8", ACENTO_SUAVE="#DCE6FA", SOBRE_ACENTO="#FFFFFF",
    ACENTO_OSCURO="#173EA8", PELIGRO_SUAVE="#FBE2DF", ENFOQUE="#FFFFFF",
    ALARMA="#B42318", CORRECTO="#1E7B45", AVISO="#8A5A00",
    ACERO_LIQUIDO="#F3A847", ACERO_TEXTO="#984C00", PAPEL="#FFFFFF", TINTA="#13203B", CORAZA="#13203B",
    E_COTA="#13203B", E_LEIDO="#1E7B45", E_ESCALA="#44444C", E_SUPUESTO="#8A5A00", E_LWD="#1D4ED8", E_DECISION="#1D4ED8",
    E_USUARIO="#13203B", E_MODIFICADO="#8A5A00", VERDE_TENUE="#B9CBF2", SERIE_2="#0E9AA7", SERIE_3="#D9480F", SERIE_5="#7048E8",
    RELOJ_FONDO="#13203B", RELOJ_MARCO="#DCE6FA", RELOJ_TAPAS="#5B8DEF",
    FRANJA="#FDF0DC", SERIE_1="#1D4ED8", EJES="#8A8A94", EJES_ABIERTOS=True,
)
TEMAS = {"oscuro": OSCURO, "claro": CLARO}
NOMBRES = {"oscuro": "Oscuro", "claro": "Claro"}


def aplicar(nombre: str) -> dict:
    """Copia el tema sobre ``tema.PALETA`` (antes de construir la ventana) y lo devuelve."""
    if nombre not in TEMAS:
        raise ValueError(f"tema desconocido: {nombre!r}; los posibles: {', '.join(TEMAS)}")
    tema.PALETA.clear()
    tema.PALETA.update(_BASE)
    tema.PALETA.update(TEMAS[nombre])
    vars(tema).update(tema.PALETA)
    tema.LINEA_ACERO = tema.PALETA["ACERO_TEXTO"]
    tema.DISENO, tema.ETIQUETA = f"estudio-{nombre}", f"Estudio ({NOMBRES[nombre].lower()})"
    return tema.PALETA


def hoja() -> str:
    """Hoja de estilo propia de «Estudio», que se suma a la de ``tema_qt``: un solo estilo de botón, secciones planas y campos sin
    adornos."""
    return _HOJA % tema.PALETA


_HOJA = """
QMainWindow { background: %(CROMO)s; }
QMainWindow::separator { background: %(CROMO)s; width: 4px; height: 4px; }
QLabel { font-size: 9pt; }

/* marco: menú, herramientas y estado */
QMenuBar { background: %(CROMO)s; color: %(TEXTO_2)s; padding: 2px 6px; font-size: 9.5pt; }
QMenuBar::item { background: transparent; padding: 5px 10px; border-radius: 4px; }
QMenuBar::item:selected { background: %(HOVER)s; color: %(TEXTO)s; }
QMenu { background: %(PANEL)s; color: %(TEXTO)s; border: 1px solid %(BORDE)s; padding: 4px; }
QMenu::item { padding: 5px 26px 5px 22px; border-radius: 3px; }
QMenu::item:selected { background: %(ACENTO)s; color: #FFFFFF; }
QMenu::item:disabled { color: %(TEXTO_3)s; }
QMenu::separator { height: 1px; background: %(LINEA)s; margin: 4px 8px; }
QToolBar#Herramientas { background: %(CROMO)s; border: none; spacing: 2px; padding: 4px; }
QToolBar#Herramientas::separator { background: %(LINEA)s; height: 1px; margin: 7px 10px; }
QToolButton { background: transparent; border: 1px solid transparent; border-radius: 5px; color: %(TEXTO_2)s; padding: 4px;
    font-size: 8.5pt; }
QToolBar#Herramientas QToolButton { padding: 7px 2px 5px 2px; }
QToolButton:hover, QToolBar QToolButton:hover { background: %(HOVER)s; border-color: transparent; color: %(TEXTO)s; }
QToolButton:pressed, QToolButton:checked, QToolBar QToolButton:checked { background: %(ACENTO_SUAVE)s; border-color: %(ACENTO)s;
    color: %(TEXTO)s; }
QToolButton:disabled { color: %(TEXTO_3)s; }
QToolButton::menu-indicator { image: none; }
QStatusBar { background: %(CROMO)s; color: %(TEXTO_3)s; border: none; font-size: 8.5pt; }
QStatusBar::item { border: none; }
QStatusBar QLabel { color: %(TEXTO_3)s; font-size: 8.5pt; padding: 0 8px; }

/* centro: nombre, cifras, aviso, dibujo y línea de tiempo */
QWidget#Centro, QWidget#LineaDeTiempo { background: %(LIENZO)s; }
QLabel#LecturaVista, QLabel#LecturaRotulo { color: %(TEXTO_3)s; font-size: 8.5pt; }
QLineEdit#Nombre { background: transparent; border: 1px solid transparent; border-radius: 4px; padding: 0 4px; margin-left: -5px;
    color: %(TEXTO)s; font-size: 15pt; font-weight: 700; }
QLineEdit#Nombre:hover { border-color: %(BORDE)s; }
QLineEdit#Nombre:focus { border-color: %(ACENTO)s; background: %(ENFOQUE)s; }
QLabel#LecturaValor { color: %(TEXTO)s; font-size: 18pt; font-weight: 400; }
QLabel#LecturaPrincipal { color: %(ACERO_TEXTO)s; font-size: 18pt; font-weight: 700; }
QLabel#LecturaObsoleta { color: %(TEXTO_3)s; font-size: 18pt; font-weight: 700; }
QLabel#Insignia { color: %(AVISO)s; border: 1px solid %(AVISO)s; border-radius: 3px; padding: 0 5px; font-size: 7pt;
    font-weight: 700; }
QLabel#Franja { background: %(FRANJA)s; color: %(TEXTO)s; padding: 7px 20px; }
QPushButton#Segmento { background: transparent; color: %(TEXTO_2)s; border: 1px solid %(BORDE)s; border-right: none; border-radius: 0;
    padding: 4px 14px; font-size: 9pt; font-weight: 500; }
QPushButton#Segmento:hover { background: %(HOVER)s; color: %(TEXTO)s; }
QPushButton#Segmento:checked { background: %(ACENTO_SUAVE)s; color: %(TEXTO)s; font-weight: 700; }
QPushButton#Segmento[lado="izq"] { border-top-left-radius: 5px; border-bottom-left-radius: 5px; }
QPushButton#Segmento[lado="der"] { border-right: 1px solid %(BORDE)s; border-top-right-radius: 5px; border-bottom-right-radius: 5px; }
QPushButton#Segmento[lado="solo"] { border-right: 1px solid %(BORDE)s; border-radius: 5px; }
QLabel#Reloj { color: %(TEXTO)s; font-size: 10pt; padding: 0 6px; }
QTabWidget::pane { border: none; background: %(LIENZO)s; }
QToolBar { background: %(LIENZO)s; }
QSlider::groove:horizontal { background: %(BORDE)s; border: none; height: 3px; border-radius: 1px; }
QSlider::sub-page:horizontal { background: %(ACENTO)s; border-radius: 1px; }
QSlider::handle:horizontal { background: %(TEXTO)s; border: none; width: 12px; height: 12px; margin: -5px 0; border-radius: 6px; }

/* paneles de datos y de resultado */
QDockWidget { color: %(TEXTO_2)s; font-size: 9pt; font-weight: 700; }
QDockWidget::title { background: %(PANEL)s; padding: 7px 12px; border-bottom: 1px solid %(LINEA)s; text-align: left; }
QWidget#Panel, QScrollArea#Columna, QWidget#ColumnaInterior, QScrollArea#Columna > QWidget > QWidget { background: %(PANEL)s; }
QScrollArea#Columna { border: none; }
QFrame#Tarjeta, QFrame#Tarjeta[tono="Ok"], QFrame#Tarjeta[tono="Aviso"], QFrame#Tarjeta[tono="Alarma"] {
    background: transparent; border: none; border-bottom: 1px solid %(LINEA)s; border-radius: 0; }
QLabel#SeccionTitulo { color: %(TEXTO)s; font-size: 9pt; font-weight: 700; }
QLabel#SeccionResumen { color: %(TEXTO_3)s; font-size: 8.5pt; }
QDoubleSpinBox, QComboBox, QLineEdit { background: %(ENFOQUE)s; border: 1px solid transparent; border-radius: 4px; padding: 3px 7px;
    font-size: 9pt; min-height: 19px; }
QDoubleSpinBox:hover, QComboBox:hover, QLineEdit:hover { border-color: %(BORDE)s; }
QDoubleSpinBox:focus, QComboBox:focus, QLineEdit:focus { border-color: %(ACENTO)s; }
QCheckBox::indicator { width: 13px; height: 13px; border: 1px solid %(TEXTO_3)s; border-radius: 3px; background: %(ENFOQUE)s; }
QCheckBox::indicator:checked { background: %(ACENTO)s; border-color: %(ACENTO)s; }
QPushButton { border-radius: 4px; padding: 5px 12px; font-size: 9pt; }
QToolTip { background: %(PANEL)s; color: %(TEXTO)s; border: 1px solid %(BORDE)s; padding: 6px 8px; }
QAbstractItemView { background: %(PANEL)s; color: %(TEXTO)s; selection-background-color: %(ACENTO)s; }
"""
