"""Los dos temas de la interfaz «Estudio»: oscuro (cromo gris carbón, como las aplicaciones de diseño) y claro (cromo gris
perla y cinta blanca, como las de oficina). El azul de TapFlow es el acento en ambos y el ámbar, el acero.

Cada tema completa los roles de ``interfaz.tema.PALETA`` (así los heredan los campos, las gráficas y los estados) y añade los
roles del cromo: ``CROMO`` (barra de pestañas de la cinta), ``CINTA`` (cuerpo de la cinta), ``PANEL`` (paneles acoplados),
``LIENZO`` (fondo de las gráficas) y ``RIEL`` (barra lateral de vistas).
"""

from __future__ import annotations

from ..interfaz import tema

_BASE = dict(tema.PALETA_TAPFLOW)

OSCURO = dict(
    CROMO="#1B1B1D", CINTA="#262629", PANEL="#232326", LIENZO="#1A1A1C", RIEL="#1F1F22", LINEA="#38383C", HOVER="#34343A",
    FONDO="#232326", SUPERFICIE="#2C2C30", SUPERFICIE_2="#34343A", SUPERFICIE_3="#1F3354", BORDE="#3E3E44",
    TEXTO="#E8E8EA", TEXTO_2="#C2C2C8", TEXTO_3="#9A9AA2", ACENTO="#4C8DFF", ACENTO_SUAVE="#1F3354", SOBRE_ACENTO="#FFFFFF",
    ACENTO_OSCURO="#3A74DA", PELIGRO_SUAVE="#4A2422", ENFOQUE="#1E1E21",
    ALARMA="#FF7A6E", CORRECTO="#5FD18F", AVISO="#F2C25B",
    ACERO_LIQUIDO="#F3A847", ACERO_TEXTO="#FFBF6B", SOBRE_ACERO="#1A1206", PAPEL="#1A1A1C", TINTA="#E8E8EA", CORAZA="#C9CDD4",
    E_COTA="#E8E8EA", E_LEIDO="#5FD18F", E_ESCALA="#C2C2C8", E_DERIVADO="#9A9AA2", E_SUPUESTO="#F2C25B", E_HEREDADO="#9A9AA2",
    E_PENDIENTE="#FF7A6E", E_LWD="#4C8DFF", E_DECISION="#4C8DFF", E_USUARIO="#E8E8EA", E_MODIFICADO="#F2C25B",
    VERDE_TENUE="#2B4677", SERIE_2="#4FD1C5", SERIE_3="#FF8A4C", SERIE_5="#B794F4",
    RELOJ_FONDO="#0F1729", RELOJ_MARCO="#DCE6FA", RELOJ_TAPAS="#4C8DFF",
    SERIE_1="#4C8DFF", EJES="#6A6A72", EJES_ABIERTOS=True,
)
CLARO = dict(
    CROMO="#E9E9EB", CINTA="#FAFAFA", PANEL="#F5F5F6", LIENZO="#FFFFFF", RIEL="#EFEFF1", LINEA="#D9D9DD", HOVER="#E3E8F4",
    FONDO="#F5F5F6", SUPERFICIE="#FFFFFF", SUPERFICIE_2="#ECECEF", SUPERFICIE_3="#DCE6FA", BORDE="#CFCFD5",
    TEXTO="#1F1F23", TEXTO_2="#44444C", TEXTO_3="#5E5E68", ACENTO="#1D4ED8", ACENTO_SUAVE="#DCE6FA", SOBRE_ACENTO="#FFFFFF",
    ACENTO_OSCURO="#173EA8", PELIGRO_SUAVE="#FBE2DF", ENFOQUE="#FFFFFF",
    ALARMA="#B42318", CORRECTO="#1E7B45", AVISO="#8A5A00",
    ACERO_LIQUIDO="#F3A847", ACERO_TEXTO="#984C00", PAPEL="#FFFFFF", TINTA="#13203B", CORAZA="#13203B",
    E_COTA="#13203B", E_LEIDO="#1E7B45", E_ESCALA="#44444C", E_SUPUESTO="#8A5A00", E_LWD="#1D4ED8", E_DECISION="#1D4ED8",
    E_USUARIO="#13203B", E_MODIFICADO="#8A5A00", VERDE_TENUE="#B9CBF2", SERIE_2="#0E9AA7", SERIE_3="#D9480F", SERIE_5="#7048E8",
    RELOJ_FONDO="#13203B", RELOJ_MARCO="#DCE6FA", RELOJ_TAPAS="#5B8DEF",
    SERIE_1="#1D4ED8", EJES="#8A8A94", EJES_ABIERTOS=True,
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
    """Hoja de estilo propia de «Estudio», que se suma a la de ``tema_qt``: secciones planas en lugar de tarjetas, controles
    densos, cinta, riel, paneles acoplados y pestañas de hoja abajo."""
    return _HOJA % tema.PALETA


_HOJA = """
QMainWindow, QWidget#Fondo { background: %(CROMO)s; }
QMainWindow::separator { background: %(LINEA)s; width: 1px; height: 1px; }

/* cinta */
QWidget#CintaPestanas { background: %(CROMO)s; }
QPushButton#CintaPestana { background: transparent; border: none; border-bottom: 2px solid transparent; border-radius: 0;
    padding: 6px 14px 5px 14px; color: %(TEXTO_2)s; font-size: 9.5pt; font-weight: 500; }
QPushButton#CintaPestana:hover { color: %(TEXTO)s; background: %(HOVER)s; }
QPushButton#CintaPestana:checked { color: %(ACENTO)s; border-bottom: 2px solid %(ACENTO)s; background: %(CINTA)s; font-weight: 700; }
QLabel#Marca { color: %(TEXTO)s; font-size: 10.5pt; font-weight: 800; letter-spacing: 1px; padding: 0 10px 0 4px; }
QWidget#CintaCuerpo { background: %(CINTA)s; border-top: 1px solid %(LINEA)s; border-bottom: 1px solid %(LINEA)s; }
QLabel#GrupoRotulo { color: %(TEXTO_3)s; font-size: 8pt; padding-top: 1px; }
QFrame#GrupoSeparador { background: %(LINEA)s; }
QToolButton { background: transparent; border: 1px solid transparent; border-radius: 4px; color: %(TEXTO)s; padding: 2px 4px;
    font-size: 8.5pt; }
QToolButton:hover { background: %(HOVER)s; border-color: %(LINEA)s; }
QToolButton:pressed, QToolButton:checked { background: %(ACENTO_SUAVE)s; border-color: %(ACENTO)s; }
QToolButton:disabled { color: %(TEXTO_3)s; }
QToolButton#Grande { padding: 3px 6px; min-width: 52px; }
QLineEdit#Buscar { background: %(PANEL)s; border: 1px solid %(LINEA)s; border-radius: 12px; padding: 3px 12px; color: %(TEXTO)s;
    font-size: 9pt; min-width: 230px; }
QLineEdit#Buscar:focus { border-color: %(ACENTO)s; }

/* lectura de resultados */
QWidget#Lectura { background: %(CINTA)s; border-bottom: 1px solid %(LINEA)s; }
QLabel#LecturaVista { color: %(TEXTO_2)s; font-size: 9pt; font-weight: 600; }
QLabel#LecturaRotulo { color: %(TEXTO_3)s; font-size: 8.5pt; }
QLabel#LecturaValor { color: %(TEXTO)s; font-size: 13pt; font-weight: 700; }
QLabel#LecturaPrincipal { color: %(ACENTO)s; font-size: 15pt; font-weight: 800; }
QLabel#LecturaObsoleta { color: %(TEXTO_3)s; font-size: 15pt; font-weight: 800; }
QLabel#Insignia { color: %(AVISO)s; border: 1px solid %(AVISO)s; border-radius: 3px; padding: 1px 6px; font-size: 8pt;
    font-weight: 700; letter-spacing: 1px; }

/* riel de vistas */
QWidget#Riel { background: %(RIEL)s; border-right: 1px solid %(LINEA)s; }
QToolButton#RielBoton { border: none; border-left: 3px solid transparent; border-radius: 0; padding: 8px 2px; color: %(TEXTO_2)s;
    font-size: 8pt; min-width: 66px; }
QToolButton#RielBoton:hover { background: %(HOVER)s; color: %(TEXTO)s; }
QToolButton#RielBoton:checked { border-left: 3px solid %(ACENTO)s; background: %(CINTA)s; color: %(ACENTO)s; font-weight: 700; }

/* paneles acoplados */
QDockWidget { color: %(TEXTO_2)s; font-size: 8.5pt; font-weight: 700; }
QDockWidget::title { background: %(CROMO)s; padding: 5px 8px; border-bottom: 1px solid %(LINEA)s; text-align: left; }
QDockWidget > QWidget, QScrollArea#Columna, QWidget#ColumnaInterior { background: %(PANEL)s; }
QScrollArea#Columna { border: none; }

/* secciones planas en lugar de tarjetas */
QFrame#Tarjeta, QFrame#Tarjeta[tono="Ok"], QFrame#Tarjeta[tono="Aviso"], QFrame#Tarjeta[tono="Alarma"] {
    background: transparent; border: none; border-bottom: 1px solid %(LINEA)s; border-radius: 0; }
QLabel#Encabezado { background: transparent; color: %(TEXTO_2)s; font-size: 8.5pt; font-weight: 700; padding: 7px 2px 3px 2px;
    border-radius: 0; letter-spacing: 0; }
QLabel#Encabezado:hover { color: %(ACENTO)s; }
QLabel { font-size: 9pt; }
QDoubleSpinBox, QComboBox, QLineEdit { padding: 2px 6px; font-size: 9pt; border-radius: 3px; min-height: 20px; }
QDoubleSpinBox, QLineEdit, QComboBox { background: %(ENFOQUE)s; }
QPushButton { border-radius: 3px; padding: 4px 10px; font-size: 8.5pt; }

/* lienzo y pestañas de hoja (abajo, como un libro de cálculo) */
QTabWidget::pane { border: none; background: %(LIENZO)s; }
QTabWidget::tab-bar:bottom { left: 6px; }
QTabBar::tab:bottom { background: %(CROMO)s; color: %(TEXTO_2)s; border: 1px solid %(LINEA)s; border-top: none; padding: 4px 14px;
    margin-right: -1px; border-bottom-left-radius: 3px; border-bottom-right-radius: 3px; }
QTabBar::tab:bottom:selected { background: %(LIENZO)s; color: %(ACENTO)s; font-weight: 700; border-bottom: 2px solid %(ACENTO)s; }
QTabBar::tab:bottom:hover { color: %(TEXTO)s; }
QToolBar { background: %(LIENZO)s; }
QSlider::groove:horizontal { background: %(SUPERFICIE_2)s; }

QStatusBar { background: %(ACENTO_OSCURO)s; color: #FFFFFF; border: none; }
QStatusBar QLabel { color: #FFFFFF; font-size: 8.5pt; }
QStatusBar QToolButton { color: #FFFFFF; border: none; font-size: 8.5pt; padding: 0 8px; }
QStatusBar QToolButton:hover { background: rgba(255, 255, 255, 40); }
QMenu { background: %(PANEL)s; color: %(TEXTO)s; border: 1px solid %(LINEA)s; }
QMenu::item:selected { background: %(ACENTO)s; color: #FFFFFF; }
QToolTip { background: %(PANEL)s; color: %(TEXTO)s; border: 1px solid %(LINEA)s; padding: 6px 8px; }
QAbstractItemView { background: %(PANEL)s; color: %(TEXTO)s; selection-background-color: %(ACENTO)s; }
"""
