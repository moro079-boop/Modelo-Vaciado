"""Pestaña «Vista 3D»: el recipiente cortado en 3D y la animación de su vaciado (PySide6). La usan la vista del horno con su
cavidad 3D (escena del horno, ``vista3d``) y la de la olla al distribuidor (escena de la olla, ``vista3d_olla``).

La animación recorre el resultado del cálculo en el tiempo: en el horno, el baño baja, el horno bascula, el chorro sigue al caudal
y la olla se llena; en la olla, su nivel baja, el chorro pasa por el tubo largo y el distribuidor recibe el acero. Cada vez que el cálculo cambia (otro tonelaje, otro diámetro, otra forma de bascular…), la
animación toma el resultado nuevo y vuelve a empezar, de modo que su ritmo y su tonelaje siguen a los datos. La velocidad de
reproducción es un múltiplo del tiempo real; el deslizador lleva a cualquier instante. Se gira con el ratón (arrastrar) y se
acerca con la rueda.
"""

from __future__ import annotations

import matplotlib
import numpy as np
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure
from PySide6.QtCore import QObject, Qt, QTimer, Signal
from PySide6.QtWidgets import QComboBox, QHBoxLayout, QLabel, QSlider, QToolButton, QVBoxLayout, QWidget

from . import vista3d as v3
from .interfaz import tema

PASO_MS = 80                                      # cada cuánto avanza la animación (ms de reloj)
VELOCIDADES = (("× 10", 10), ("× 30", 30), ("× 60", 60), ("× 120", 120), ("× 300", 300), ("× 600", 600))


def colores() -> dict:
    P = tema.PALETA
    return {"pared": P["TEXTO_3"], "corte": P["TEXTO"], "acero": P["ACERO_LIQUIDO"], "acero_corte": P.get("ACERO_CORTE", "#D9822B"),
            "piso": P.get("HACHURA", "#B39560")}


class Reproductor(QObject):
    """El instante que se muestra de un resultado y su reproducción a un múltiplo del tiempo real. Una página tiene uno solo: lo
    siguen la vista 3D, el corte, el esquema, las tendencias y la línea de tiempo."""

    cambio = Signal()                 # otro instante u otro resultado
    estado = Signal()                 # empezó o se detuvo la reproducción, o cambió la velocidad

    def __init__(self, padre=None, velocidad: int = 30):
        super().__init__(padre)
        self.resultado = None
        self.t, self.i = 0.0, 0
        self.velocidad = velocidad
        self.reloj = QTimer(self)
        self.reloj.setInterval(PASO_MS)
        self.reloj.timeout.connect(self.avanzar)

    @property
    def duracion(self) -> float:
        return float(self.resultado.t[-1]) if self.resultado is not None else 0.0

    @property
    def reproduciendo(self) -> bool:
        return self.reloj.isActive()

    def poner(self, resultado) -> None:
        """Un resultado nuevo: vuelve al inicio y sigue reproduciéndose si lo estaba."""
        self.resultado = resultado
        self.ir_a(0.0)

    def poner_velocidad(self, velocidad: int) -> None:
        self.velocidad = int(velocidad)
        self.estado.emit()

    def ir_a(self, t: float) -> None:
        if self.resultado is None:
            return
        self.t = min(max(t, 0.0), self.duracion)
        self.i = min(int(np.searchsorted(self.resultado.t, self.t)), len(self.resultado.t) - 1)
        self.cambio.emit()

    def alternar(self) -> None:
        if self.reproduciendo:
            self.detener()
        elif self.resultado is not None:
            if self.t >= self.duracion:
                self.ir_a(0.0)
            self.reloj.start()
            self.estado.emit()

    def detener(self) -> None:
        if self.reproduciendo:
            self.reloj.stop()
            self.estado.emit()

    def avanzar(self) -> None:
        t = self.t + PASO_MS / 1000.0 * float(self.velocidad)
        if t >= self.duracion:
            self.detener()
        self.ir_a(t)


class Lienzo3D(FigureCanvasQTAgg):
    def __init__(self):
        with matplotlib.rc_context(tema.estilo_matplotlib()):
            self.figura = Figure(figsize=(8, 5))
            self.ejes = self.figura.add_subplot(projection="3d")
        self.figura.subplots_adjust(0, 0, 1, 1)
        super().__init__(self.figura)
        self.ejes.set_facecolor(tema.PALETA["PAPEL"])
        self.elevacion, self.azimut = 22.0, -58.0


class Vista3D(QWidget):
    def __init__(self):
        super().__init__()
        self.resultado = None
        self.malla: v3.MallaHorno | None = None
        self.escena = None
        self._pendiente = False                   # el instante cambió con la vista oculta: se dibuja al mostrarla
        self.reproductor = Reproductor(self)
        self.reproductor.cambio.connect(self._al_cambiar)
        self.reproductor.estado.connect(self._al_cambiar_estado)
        v = QVBoxLayout(self)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(4)
        self.lienzo = Lienzo3D()
        v.addWidget(self.lienzo, 1)
        self.controles = QWidget()                # los oculta la ventana «Estudio», que tiene su propia línea de tiempo
        fila = QHBoxLayout(self.controles)
        fila.setContentsMargins(8, 0, 8, 4)
        self.boton = QToolButton()
        self.boton.setText("▶")
        self.boton.setToolTip("Reproducir o pausar el vaciado (Espacio)")
        self.boton.clicked.connect(self.alternar)
        self.boton.setShortcut(Qt.Key.Key_Space)
        fila.addWidget(self.boton)
        self.inicio = QToolButton()
        self.inicio.setText("⏮")
        self.inicio.setToolTip("Volver al inicio de la colada")
        self.inicio.clicked.connect(lambda: self.ir_a(0.0))
        fila.addWidget(self.inicio)
        self.deslizador = QSlider(Qt.Orientation.Horizontal)
        self.deslizador.setRange(0, 1000)
        self.deslizador.sliderMoved.connect(lambda k: self.ir_a(k / 1000 * self._duracion()))
        fila.addWidget(self.deslizador, 1)
        self.velocidad = QComboBox()
        for texto, factor in VELOCIDADES:
            self.velocidad.addItem(texto, factor)
        self.velocidad.setCurrentIndex(1)
        self.velocidad.setToolTip("Velocidad de reproducción respecto del tiempo real")
        self.velocidad.currentIndexChanged.connect(lambda _i: self.reproductor.poner_velocidad(self.velocidad.currentData()))
        fila.addWidget(self.velocidad)
        self.rotulo = QLabel("—")
        self.rotulo.setMinimumWidth(360)
        fila.addWidget(self.rotulo)
        v.addWidget(self.controles)

    # -- datos ---------------------------------------------------------------------------------------------------------------
    def poner(self, resultado, malla: v3.MallaHorno) -> None:
        """Un resultado nuevo del horno: la animación vuelve al inicio y sigue reproduciéndose si lo estaba."""
        from .vista3d_olla import EscenaHorno

        self.malla = malla
        self.poner_escena(EscenaHorno(resultado, malla))

    def poner_escena(self, escena) -> None:
        """Una escena nueva (``EscenaHorno`` o ``EscenaOlla``): la animación vuelve al inicio y sigue si lo estaba. La primera vez
        toma la velocidad de reproducción propia de la escena."""
        primera = self.escena is None
        self.escena, self.resultado = escena, escena.resultado
        if primera:
            i = self.velocidad.findData(escena.velocidad)
            if i >= 0:
                self.velocidad.setCurrentIndex(i)
        if self.reproductor.resultado is not escena.resultado:
            self.reproductor.poner(escena.resultado)
        else:
            self._al_cambiar()

    def _duracion(self) -> float:
        return self.reproductor.duracion

    @property
    def _t(self) -> float:
        return self.reproductor.t

    @property
    def _i(self) -> int:
        return self.reproductor.i

    @property
    def reproduciendo(self) -> bool:
        return self.reproductor.reproduciendo

    def alternar(self):
        self.reproductor.alternar()

    def detener(self):
        self.reproductor.detener()

    def ir_a(self, t: float) -> None:
        self.reproductor.ir_a(t)

    def _avanzar(self):
        self.reproductor.avanzar()

    def _al_cambiar_estado(self):
        self.boton.setText("❚❚" if self.reproduciendo else "▶")
        i = self.velocidad.findData(self.reproductor.velocidad)
        if i >= 0 and i != self.velocidad.currentIndex():
            self.velocidad.setCurrentIndex(i)

    def _al_cambiar(self):
        if self.escena is None or self.escena.resultado is not self.reproductor.resultado:
            return                                 # la escena del resultado nuevo llega con «poner_escena»
        if self.isVisible():
            self.dibujar()
        else:
            self._pendiente = True

    def showEvent(self, evento):
        super().showEvent(evento)
        if self._pendiente:
            self.dibujar()

    # -- dibujo --------------------------------------------------------------------------------------------------------------
    def estado(self) -> v3.Estado:
        return v3.estado_de(self.resultado, self._i)

    def dibujar(self) -> None:
        if self.escena is None:
            return
        self._pendiente = False
        ax = self.lienzo.ejes
        if self._dibujado():
            self.lienzo.elevacion, self.lienzo.azimut = ax.elev, ax.azim        # conserva el giro que haya hecho el usuario
        self.escena.dibujar(ax, self._i, colores())
        ax.view_init(elev=self.lienzo.elevacion, azim=self.lienzo.azimut)
        self.lienzo.draw_idle()
        d = self._duracion()
        self.deslizador.blockSignals(True)
        self.deslizador.setValue(int(round(1000 * self._t / d)) if d > 0 else 0)
        self.deslizador.blockSignals(False)
        self.rotulo.setText(self.escena.texto(self._i))

    def hideEvent(self, evento):
        try:
            self.detener()                  # fuera de la vista, la animación no gasta
        except RuntimeError:                # al cerrar el programa, el botón puede haberse destruido antes
            pass
        super().hideEvent(evento)

    def _dibujado(self) -> bool:
        return bool(self.lienzo.ejes.collections or self.lienzo.ejes.lines)
