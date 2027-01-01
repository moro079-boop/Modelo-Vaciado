"""Piezas de «Estudio»: el selector de dibujo, las secciones que se pliegan con su resumen, las tendencias con el instante
mostrado y la línea de tiempo. Sólo dibujan y avisan; el cálculo está en las páginas.
"""

from __future__ import annotations

import numpy as np
from PySide6.QtCore import QEvent, QObject, QPointF, QRectF, QSize, Qt, Signal
from PySide6.QtGui import QColor, QPainter, QPen, QPolygonF
from PySide6.QtWidgets import (QAbstractSpinBox, QButtonGroup, QComboBox, QDoubleSpinBox, QFormLayout, QHBoxLayout, QLabel,
                               QPushButton, QSlider, QToolButton, QVBoxLayout, QWidget)

from ..interfaz import tema
from ..ventana_3d import VELOCIDADES
from . import iconos


class Segmentos(QWidget):
    """Dos o tres opciones excluyentes en una fila: «3D | Corte | Gráficas»."""

    elegido = Signal(int)

    def __init__(self, textos=(), ayudas=()):
        super().__init__()
        self.setObjectName("Segmentos")
        h = QHBoxLayout(self)
        h.setContentsMargins(0, 0, 0, 0)
        h.setSpacing(0)
        self._grupo = QButtonGroup(self)
        self._grupo.idClicked.connect(self.elegido)
        self.poner(textos, ayudas)

    def poner(self, textos, ayudas=()):
        for b in self._grupo.buttons():
            self._grupo.removeButton(b)
            b.hide()
            b.deleteLater()
        for i, texto in enumerate(textos):
            b = QPushButton(texto)
            b.setObjectName("Segmento")
            b.setProperty("lado", "solo" if len(textos) == 1 else "izq" if i == 0 else "der" if i == len(textos) - 1 else "medio")
            b.setCheckable(True)
            b.setFocusPolicy(Qt.FocusPolicy.NoFocus)
            if i < len(ayudas):
                b.setToolTip(ayudas[i])
            self._grupo.addButton(b, i)
            self.layout().addWidget(b)

    def marcar(self, i: int):
        b = self._grupo.button(i)
        if b is not None:
            b.setChecked(True)

    def textos(self) -> list[str]:
        return [b.text() for b in self._grupo.buttons()]


class SinRuedaAccidental(QObject):
    """La rueda del ratón desplaza el panel de datos; sólo cambia un valor si el campo tiene el foco."""

    def eventFilter(self, objeto, evento):
        if evento.type() == QEvent.Type.Wheel and not objeto.hasFocus():
            evento.ignore()
            return True
        return False


class Seccion(QWidget):
    """El encabezado de un grupo de datos: un clic lo pliega o lo despliega. Plegado, enseña a la derecha sus primeros valores."""

    def __init__(self, titulo: str, cuerpo: QWidget, resumen, abierta: bool = True):
        super().__init__()
        self.setObjectName("Seccion")
        self.cuerpo, self._resumen = cuerpo, resumen
        self.titulo = titulo
        h = QHBoxLayout(self)
        h.setContentsMargins(0, 8, 0, 4)
        self.rotulo, self.valor = QLabel(), QLabel()
        self.rotulo.setObjectName("SeccionTitulo")
        self.valor.setObjectName("SeccionResumen")
        h.addWidget(self.rotulo)
        h.addStretch(1)
        h.addWidget(self.valor)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.abrir(abierta)

    @property
    def abierta(self) -> bool:
        return not self.cuerpo.isHidden()

    def abrir(self, abierta: bool):
        self.cuerpo.setVisible(abierta)
        self.actualizar()

    def actualizar(self):
        self.rotulo.setText(("▾  " if self.abierta else "▸  ") + self.titulo)
        self.valor.setText("" if self.abierta else self._resumen())

    def mouseReleaseEvent(self, evento):
        self.abrir(not self.abierta)
        super().mouseReleaseEvent(evento)


def resumen_de(cuerpo: QWidget) -> str:
    """Los dos primeros valores numéricos que se usan en una sección, con su rótulo corto: «C_d 0.731 · Caída 0 mm»."""
    partes = []
    for f in cuerpo.findChildren(QFormLayout):
        for fila in range(f.rowCount()):
            campo, rotulo = f.itemAt(fila, QFormLayout.ItemRole.FieldRole), f.itemAt(fila, QFormLayout.ItemRole.LabelRole)
            if campo is None or rotulo is None or campo.widget() is None or campo.widget().isHidden():
                continue
            w = campo.widget()
            s = w if isinstance(w, QDoubleSpinBox) else w.findChild(QDoubleSpinBox)
            if s is not None:
                partes.append(f"{getattr(rotulo.widget(), 'texto', rotulo.widget().text())} {s.text()}")
    texto = " · ".join(partes[:2])
    return texto if len(texto) <= 26 else partes[0]


# Opciones de las listas que no caben en el panel: lo que se lee en él (el texto completo queda en su ayuda).
OPCIONES = {"Coeficiente de descarga": "C_d", "Pérdidas explícitas": "Pérdidas", "Olla de la planta": "De planta",
            "Definida por el usuario": "Simple", "el diámetro": "Diámetro", "el área": "Área", "A nivel constante": "Nivel fijo", "Se llena durante el vaciado": "Se llena",
            "Continuo: lo que permite el panel": "Continuo", "Por escalones": "Escalones", "la boca del canal": "la boca",
            "la salida del canal": "la salida"}


def vestir_datos(columna: QWidget, plegadas=()) -> list[Seccion]:
    """Da a un panel de datos la forma de «Estudio»: secciones planas que se pliegan, rótulos de un mismo ancho y campos sin
    flechas (el valor cambia al escribirlo, con las flechas del teclado o al arrastrar su rótulo)."""
    secciones = []
    columna.widget().layout().setContentsMargins(8, 0, 12, 8)
    for encabezado in columna.findChildren(QLabel, "Encabezado"):
        marco = encabezado.parentWidget()
        cuerpo = next(w for w in marco.findChildren(QWidget, options=Qt.FindChildOption.FindDirectChildrenOnly) if w is not encabezado)
        cuerpo.layout().setContentsMargins(14, 2, 2, 10)
        titulo = encabezado.text().capitalize()
        s = Seccion(titulo, cuerpo, lambda c=cuerpo: resumen_de(c), titulo not in plegadas)
        encabezado.hide()
        marco.layout().insertWidget(0, s)
        secciones.append(s)
    rueda = SinRuedaAccidental(columna)
    for s in columna.findChildren(QDoubleSpinBox):
        s.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.NoButtons)
        s.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        s.installEventFilter(rueda)
        s.setMinimumWidth(0)
        s.valueChanged.connect(lambda _v: [x.actualizar() for x in secciones if not x.abierta])
    for lista in columna.findChildren(QComboBox):
        lista.setMinimumContentsLength(4)
        for i in range(lista.count()):
            completo = lista.itemText(i)
            if completo in OPCIONES:
                lista.setItemText(i, OPCIONES[completo])
                lista.setItemData(i, completo, Qt.ItemDataRole.ToolTipRole)
    for f in columna.findChildren(QFormLayout):
        f.setHorizontalSpacing(8)
        for fila in range(f.rowCount()):
            rotulo = f.itemAt(fila, QFormLayout.ItemRole.LabelRole)
            if rotulo is not None and rotulo.widget() is not None:
                rotulo.widget().setFixedSize(130, 27)
    return secciones


class Tendencia(QWidget):
    """Una serie en el tiempo sin marco ni ejes: su valor en el instante mostrado arriba a la derecha y lo ya recorrido en color
    pleno. Un clic o un arrastre lleva el vaciado a ese instante."""

    instante = Signal(float)            # fracción del vaciado, de 0 a 1

    def __init__(self, titulo: str, unidad: str, decimales: int, color: str):
        super().__init__()
        self.titulo, self.unidad, self.decimales, self.color = titulo, unidad, decimales, color
        self.t = self.y = None
        self.i = 0
        self.setMinimumHeight(64)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

    def sizeHint(self):
        return QSize(240, 104)

    def poner(self, t, y):
        self.t, self.y, self.i = np.asarray(t, dtype=float), np.asarray(y, dtype=float), 0
        self.update()

    def ir_a(self, i: int):
        self.i = i
        self.update()

    def _mover(self, evento):
        if self.t is not None and self.width() > 1:
            self.instante.emit(min(max(evento.position().x() / (self.width() - 1), 0.0), 1.0))

    mousePressEvent = _mover
    mouseMoveEvent = _mover

    def paintEvent(self, _evento):
        P = tema.PALETA
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        ancho, alto = self.width(), self.height()
        letra = self.font()
        letra.setPointSizeF(8.5)
        p.setFont(letra)
        p.setPen(QColor(P["TEXTO_3"]))
        p.drawText(QRectF(0, 0, ancho, 18), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, self.titulo)
        if self.t is None or len(self.t) < 2:
            return
        i = min(self.i, len(self.t) - 1)
        letra.setBold(True)
        letra.setPointSizeF(9.5)
        p.setFont(letra)
        p.setPen(QColor(P["TEXTO"]))
        p.drawText(QRectF(0, 0, ancho, 18), Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
                   f"{self.y[i]:.{self.decimales}f} {self.unidad}")
        r = QRectF(0, 26, ancho - 1, alto - 36)
        maximo = float(np.nanmax(self.y)) or 1.0                     # desde cero: la altura de la curva se compara a simple vista
        paso = max(1, len(self.t) // max(1, int(r.width())))
        x = r.left() + r.width() * self.t / self.t[-1]
        y = r.bottom() - r.height() * np.clip(self.y / maximo, 0.0, None)
        puntos = lambda a, b: QPolygonF([QPointF(x[k], y[k]) for k in (*range(a, b, paso), b)])  # noqa: E731
        p.setPen(QPen(QColor(P["LINEA"]), 1))
        p.drawLine(r.bottomLeft(), r.bottomRight())
        color, futuro = QColor(self.color), QColor(self.color)
        futuro.setAlpha(95)
        p.setPen(QPen(futuro, 1.5))
        p.drawPolyline(puntos(i, len(x) - 1))
        if i:
            p.setPen(QPen(color, 2.0))
            p.drawPolyline(puntos(0, i))
        p.setPen(QPen(QColor(P["TEXTO_3"]), 1, Qt.PenStyle.DotLine))
        p.drawLine(QPointF(x[i], r.top()), QPointF(x[i], r.bottom()))
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(color)
        p.drawEllipse(QPointF(x[i], y[i]), 3.2, 3.2)


class Tendencias(QWidget):
    """Las series de un resultado, una bajo otra, con el instante del reproductor de su página."""

    def __init__(self):
        super().__init__()
        self.capa = QVBoxLayout(self)
        self.capa.setContentsMargins(0, 0, 0, 0)
        self.capa.setSpacing(6)
        self.lista: list[Tendencia] = []
        self._reproductor = None

    def poner(self, t, series, reproductor):
        """``series``: (título, unidad, decimales, color, valores) por cada una."""
        self._reproductor = reproductor
        if [(s[0], s[3]) for s in series] != [(x.titulo, x.color) for x in self.lista]:
            for x in self.lista:
                self.capa.removeWidget(x)
                x.hide()
                x.deleteLater()
            self.lista = [Tendencia(*s[:4]) for s in series]
            for x in self.lista:
                x.instante.connect(lambda f: self._reproductor.ir_a(f * self._reproductor.duracion))
                self.capa.addWidget(x, 1)
        for x, s in zip(self.lista, series):
            x.poner(t, s[4])
        self.ir_a(reproductor.i)

    def ir_a(self, i: int):
        for x in self.lista:
            x.ir_a(i)


class LineaDeTiempo(QWidget):
    """Inicio, reproducir, deslizador, reloj y velocidad: el único control del instante, común al 3D, al corte, al esquema y a
    las tendencias."""

    def __init__(self):
        super().__init__()
        self.setObjectName("LineaDeTiempo")
        self.reproductor = None
        h = QHBoxLayout(self)
        h.setContentsMargins(12, 6, 12, 6)
        h.setSpacing(6)
        self.inicio, self.boton = QToolButton(), QToolButton()
        for b, ayuda in ((self.inicio, "Volver al inicio (Inicio)"), (self.boton, "Reproducir o pausar (Espacio)")):
            b.setIconSize(QSize(20, 20))
            b.setToolTip(ayuda)
            b.setFocusPolicy(Qt.FocusPolicy.NoFocus)
            h.addWidget(b)
        self.inicio.setIcon(iconos.icono("inicio"))
        self.inicio.clicked.connect(lambda: self.reproductor.ir_a(0.0))
        self.boton.clicked.connect(lambda: self.reproductor.alternar())
        self.deslizador = QSlider(Qt.Orientation.Horizontal)
        self.deslizador.setRange(0, 1000)
        self.deslizador.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.deslizador.valueChanged.connect(lambda k: self.reproductor.ir_a(k / 1000 * self.reproductor.duracion))
        h.addWidget(self.deslizador, 1)
        self.reloj = QLabel("—")
        self.reloj.setObjectName("Reloj")
        h.addWidget(self.reloj)
        self.velocidad = QComboBox()
        for texto, factor in VELOCIDADES:
            self.velocidad.addItem(texto, factor)
        self.velocidad.setToolTip("Velocidad respecto del tiempo real")
        self.velocidad.currentIndexChanged.connect(lambda _i: self.reproductor.poner_velocidad(self.velocidad.currentData()))
        self.velocidad.setFocusPolicy(Qt.FocusPolicy.ClickFocus)
        h.addWidget(self.velocidad)

    def seguir(self, reproductor):
        """Pasa a mandar sobre el reproductor de otra página."""
        if self.reproductor is not None:
            self.reproductor.cambio.disconnect(self.actualizar)
            self.reproductor.estado.disconnect(self.actualizar)
        self.reproductor = reproductor
        reproductor.cambio.connect(self.actualizar)
        reproductor.estado.connect(self.actualizar)
        self.actualizar()

    def actualizar(self):
        r = self.reproductor
        for w in (self.deslizador, self.velocidad):
            w.blockSignals(True)
        self.deslizador.setValue(round(1000 * r.t / r.duracion) if r.duracion > 0 else 0)
        self.velocidad.setCurrentIndex(max(self.velocidad.findData(r.velocidad), 0))
        for w in (self.deslizador, self.velocidad):
            w.blockSignals(False)
        self.boton.setIcon(iconos.icono("pausa" if r.reproduciendo else "reproducir"))
        t, total = (divmod(round(x), 60) for x in (r.t, r.duracion))
        self.reloj.setText(f"{t[0]}:{t[1]:02d} / {total[0]}:{total[1]:02d} min")
        self.setEnabled(r.resultado is not None)
