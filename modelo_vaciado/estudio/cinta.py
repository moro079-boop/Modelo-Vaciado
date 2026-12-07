"""La cinta de comandos de «Estudio»: pestañas arriba, grupos de botones con su rótulo debajo, botones grandes para lo frecuente
y columnas de botones pequeños para lo demás. Un doble clic en una pestaña (o Ctrl+F1) la pliega y deja más espacio al lienzo.
"""

from __future__ import annotations

from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QAction, QKeySequence
from PySide6.QtWidgets import (QButtonGroup, QFrame, QHBoxLayout, QLabel, QPushButton, QStackedWidget, QToolButton, QVBoxLayout,
                               QWidget)

from . import iconos


def accion(padre, texto: str, nombre_icono: str, descripcion: str, al_activar, atajo: str | None = None,
           alternable: bool = False) -> QAction:
    """Una acción con su ayuda ampliada: el nombre en negrita, el atajo y una frase que dice qué hace."""
    a = QAction(iconos.icono(nombre_icono), texto, padre)
    if atajo:
        a.setShortcut(QKeySequence(atajo))
    a.setCheckable(alternable)
    a.setToolTip(f"<b>{texto.replace('&', '')}</b>" + (f"&nbsp;&nbsp;<span style='opacity:.7'>{QKeySequence(atajo).toString()}</span>"
                                                        if atajo else "") + f"<br>{descripcion}")
    a.setStatusTip(descripcion)
    a.triggered.connect(lambda _=False: al_activar())
    padre.addAction(a)
    return a


class Grupo(QWidget):
    def __init__(self, rotulo: str):
        super().__init__()
        v = QVBoxLayout(self)
        v.setContentsMargins(4, 2, 4, 0)
        v.setSpacing(0)
        self.fila = QHBoxLayout()
        self.fila.setSpacing(2)
        v.addLayout(self.fila, 1)
        r = QLabel(rotulo)
        r.setObjectName("GrupoRotulo")
        r.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        v.addWidget(r)

    def grande(self, a: QAction) -> QToolButton:
        b = QToolButton()
        b.setObjectName("Grande")
        b.setDefaultAction(a)
        b.setIconSize(QSize(30, 30))
        b.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
        b.setAutoRaise(True)
        self.fila.addWidget(b)
        return b

    def pequenos(self, acciones) -> list[QToolButton]:
        col = QVBoxLayout()
        col.setSpacing(0)
        botones = []
        for a in acciones:
            b = QToolButton()
            b.setDefaultAction(a)
            b.setIconSize(QSize(18, 18))
            b.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
            b.setAutoRaise(True)
            col.addWidget(b, 0, Qt.AlignmentFlag.AlignLeft)
            botones.append(b)
        col.addStretch(1)
        self.fila.addLayout(col)
        return botones


class Cinta(QWidget):
    def __init__(self, marca: str, icono_marca):
        super().__init__()
        v = QVBoxLayout(self)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(0)
        self.fila_pestanas = QWidget()
        self.fila_pestanas.setObjectName("CintaPestanas")
        h = QHBoxLayout(self.fila_pestanas)
        h.setContentsMargins(8, 2, 8, 0)
        h.setSpacing(0)
        logo = QLabel()
        logo.setPixmap(icono_marca.pixmap(20, 20))
        h.addWidget(logo)
        etiqueta = QLabel(marca)
        etiqueta.setObjectName("Marca")
        h.addWidget(etiqueta)
        self._capa_pestanas = h
        self._derecha = QHBoxLayout()
        self._derecha.setSpacing(6)
        h.addStretch(1)
        h.addLayout(self._derecha)
        v.addWidget(self.fila_pestanas)
        self.cuerpo = QStackedWidget()
        self.cuerpo.setObjectName("CintaCuerpo")
        self.cuerpo.setFixedHeight(92)
        v.addWidget(self.cuerpo)
        self._grupo = QButtonGroup(self)
        self._grupo.setExclusive(True)
        self.pestanas: list[QPushButton] = []
        self.plegada = False

    def agregar_a_la_derecha(self, w: QWidget):
        self._derecha.addWidget(w)

    def pagina(self, nombre: str) -> "PaginaCinta":
        b = QPushButton(nombre)
        b.setObjectName("CintaPestana")
        b.setCheckable(True)
        i = len(self.pestanas)
        b.clicked.connect(lambda _=False, i=i: self.elegir(i))
        b.mouseDoubleClickEvent = lambda _e: self.plegar(not self.plegada)
        b.setToolTip("Doble clic: plegar o desplegar la cinta (Ctrl+F1)")
        self._grupo.addButton(b, i)
        self._capa_pestanas.insertWidget(2 + i, b)
        self.pestanas.append(b)
        p = PaginaCinta()
        self.cuerpo.addWidget(p)
        if i == 0:
            self.elegir(0)
        return p

    def elegir(self, i: int):
        self.cuerpo.setCurrentIndex(i)
        self.pestanas[i].setChecked(True)
        if self.plegada:
            self.cuerpo.setVisible(True)

    def plegar(self, plegada: bool):
        self.plegada = plegada
        self.cuerpo.setVisible(not plegada)


class PaginaCinta(QWidget):
    def __init__(self):
        super().__init__()
        self.capa = QHBoxLayout(self)
        self.capa.setContentsMargins(6, 4, 6, 2)
        self.capa.setSpacing(4)
        self.capa.addStretch(1)

    def grupo(self, rotulo: str) -> Grupo:
        if self.capa.count() > 1:
            sep = QFrame()
            sep.setObjectName("GrupoSeparador")
            sep.setFixedWidth(1)
            self.capa.insertWidget(self.capa.count() - 1, sep)
        g = Grupo(rotulo)
        self.capa.insertWidget(self.capa.count() - 1, g)
        return g
