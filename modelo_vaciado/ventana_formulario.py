"""Piezas de interfaz comunes a las páginas de TapFlow, sobre los componentes Qt de LWD-EAF."""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication, QDoubleSpinBox, QFormLayout, QGridLayout, QLabel, QScrollArea, QVBoxLayout, QWidget

from .interfaz.widgets import boton, tarjeta

# Lo que hace cada botón de la barra de las gráficas, en español (Matplotlib los trae en inglés).
_BARRA = {"Home": "Vista inicial",
          "Pan": "Desplazar (botón izquierdo) y ampliar un eje (botón derecho)", "Zoom": "Ampliar un rectángulo",
          "Save": "Guardar la gráfica como imagen"}
_ICONOS = {"Home": "home", "Pan": "move", "Zoom": "zoom_to_rect", "Save": "filesave"}


def formulario(capa, titulo: str) -> QFormLayout:
    """Una tarjeta con su título y un formulario etiqueta · campo dentro."""
    _, cuerpo = tarjeta(capa, titulo)
    f = QFormLayout()
    f.setContentsMargins(0, 0, 0, 0)
    f.setVerticalSpacing(6)
    f.setLabelAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
    cuerpo.addLayout(f)
    return f


def escala(px: int) -> int:
    """Un ancho fijo en píxeles, crecido con la letra de la aplicación (la base es la letra de 10 puntos)."""
    return int(px * max(QApplication.font().pointSizeF(), 10.0) / 10.0)


def _tenido(nombre: str):
    """El icono de Matplotlib (sus PNG) en el color del texto del diseño: Matplotlib lo pinta blanco o negro según el fondo que
    deduce, y en esta ventana lo deducía mal."""
    from pathlib import Path

    import matplotlib
    from PySide6.QtGui import QColor, QIcon, QPainter, QPixmap

    from .interfaz import tema

    carpeta = Path(matplotlib.get_data_path()) / "images"
    nuevo = QIcon()
    for archivo in (f"{nombre}.png", f"{nombre}_large.png"):
        if not (carpeta / archivo).is_file():
            continue
        imagen = QPixmap(str(carpeta / archivo))
        pincel = QPainter(imagen)
        pincel.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceIn)
        pincel.fillRect(imagen.rect(), QColor(tema.PALETA["TEXTO_2"]))
        pincel.end()
        nuevo.addPixmap(imagen)
    return nuevo


def con_barra(lienzo) -> QWidget:
    """El lienzo de Matplotlib con su barra de herramientas (vista inicial, desplazar, ampliar, guardar la imagen)."""
    from matplotlib.backends.backend_qtagg import NavigationToolbar2QT

    caja = QWidget()
    v = QVBoxLayout(caja)
    v.setContentsMargins(0, 0, 0, 0)
    v.setSpacing(0)
    barra = NavigationToolbar2QT(lienzo, caja, coordinates=True)
    for accion in barra.actions():
        texto = accion.text()
        if texto in ("Subplots", "Customize", "Back", "Forward"):
            accion.setVisible(False)
        elif texto in _BARRA:
            accion.setToolTip(_BARRA[texto])
            accion.setIcon(_tenido(_ICONOS[texto]))
    lienzo.barra = barra
    v.addWidget(barra)
    v.addWidget(lienzo, 1)
    return caja


def nota_sin_comparar() -> QLabel:
    """Lo que se lee en «Comparar» mientras no hay escenarios."""
    nota = QLabel("Todavía no hay escenarios para comparar.\nCambie los datos y añada cada caso con «Añadir el escenario actual» (Ctrl+D).")
    nota.setAlignment(Qt.AlignmentFlag.AlignCenter)
    nota.setProperty("clase", "tenue")
    return nota


def tabla_de_detalle(filas) -> str:
    """Filas (rótulo, valor) en HTML, con la unidad junto al valor: «Carga inicial / final, mm» → «969 / 151 mm»."""
    from .interfaz import tema

    L = []
    for rotulo, valor in filas:
        if ", " in rotulo:
            rotulo, unidad = rotulo.rsplit(", ", 1)
            cifra, parte, resto = valor.partition(" (")
            valor = f"{cifra} {'°' if unidad == 'grados' else unidad}{parte}{resto}"
        L.append(f"<tr><td style='color:{tema.PALETA['TEXTO_2']}'>{rotulo}</td><td align='right' style='white-space:nowrap'>"
                 f"<b>{valor}</b></td></tr>")
    return "<table width='100%' cellspacing='0' cellpadding='2'>" + "".join(L) + "</table>"


def rotulos_que_se_arrastran(panel: QWidget) -> None:
    """Cambia los rótulos de los campos numéricos de ``panel`` por los que se arrastran (``EtiquetaArrastre``)."""
    for f in panel.findChildren(QFormLayout):
        for fila in range(f.rowCount()):
            campo = f.itemAt(fila, QFormLayout.ItemRole.FieldRole)
            rotulo = f.itemAt(fila, QFormLayout.ItemRole.LabelRole)
            if campo is None or rotulo is None or not isinstance(campo.widget(), QDoubleSpinBox):
                continue
            viejo, completo = rotulo.widget(), campo.widget().toolTip()
            f.removeItem(rotulo)
            f.setWidget(fila, QFormLayout.ItemRole.LabelRole, EtiquetaArrastre(viejo.text(), campo.widget(), completo or viejo.text()))
            viejo.hide()
            viejo.deleteLater()


def botonera(filas) -> QWidget:
    """Botones en filas: ((texto, ayuda, acción), …) por fila; los de una fila se reparten el ancho."""
    caja = QWidget()
    g = QGridLayout(caja)
    g.setContentsMargins(0, 0, 0, 0)
    g.setSpacing(5)
    for i, fila in enumerate(filas):
        for j, (texto, ayuda, accion) in enumerate(fila):
            b = boton(texto, accion)
            b.setToolTip(ayuda)
            g.addWidget(b, i, j * 6 // len(fila), 1, 6 // len(fila))
    return caja


def columna_derecha(contenido: QWidget, ancho: int = 290) -> QScrollArea:
    """La columna del resultado, con desplazamiento vertical si la pantalla es baja (1 280 × 720)."""
    barra = QScrollArea()
    barra.setObjectName("Columna")
    contenido.setObjectName("ColumnaInterior")
    barra.setWidget(contenido)
    barra.setWidgetResizable(True)
    barra.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
    barra.setFixedWidth(escala(ancho) + 12)
    return barra


class EtiquetaArrastre(QLabel):
    """Rótulo de un campo numérico que cambia el valor al arrastrarlo en horizontal (un paso cada 4 px; con Mayúsculas, diez;
    con Ctrl, un décimo). Lleva a la derecha la marca del estado del dato; el rótulo completo y el estado van en la ayuda."""

    def __init__(self, texto: str, campo, completo: str = ""):
        super().__init__(texto)
        self.campo, self.texto, self.completo = campo, texto, completo or texto
        self._x = None
        self._marca = ("", "", "")
        self.setCursor(Qt.CursorShape.SizeHorCursor)
        self.setTextFormat(Qt.TextFormat.RichText)
        self.poner_estado("", "", "")

    def poner_estado(self, marca: str, color: str, estado: str) -> None:
        self._marca = (marca, color, estado)
        self.setText(f"{self.texto}&nbsp;<span style='color:{color}'>{marca}</span>" if marca else self.texto)
        self.setToolTip(f"<b>{self.completo}</b><br>{estado}<br><i>Arrastre el rótulo para cambiar el valor.</i>"
                        if estado else f"<b>{self.completo}</b>")

    def mousePressEvent(self, evento):
        if evento.button() == Qt.MouseButton.LeftButton and self.campo.isEnabled():
            self._x = evento.position().x()
        super().mousePressEvent(evento)

    def mouseMoveEvent(self, evento):
        if self._x is None:
            return super().mouseMoveEvent(evento)
        pasos = int((evento.position().x() - self._x) / 4)
        if pasos:
            factor = 10.0 if evento.modifiers() & Qt.KeyboardModifier.ShiftModifier else (
                0.1 if evento.modifiers() & Qt.KeyboardModifier.ControlModifier else 1.0)
            self.campo.setValue(self.campo.value() + pasos * factor * self.campo.singleStep())
            self._x += pasos * 4

    def mouseReleaseEvent(self, evento):
        self._x = None
        super().mouseReleaseEvent(evento)
