"""Piezas comunes de la ventana (PySide6): la aplicación de Qt, el lienzo de Matplotlib, la página del horno con su cavidad 3D,
las cifras de cabecera de una página y el precalentado de la cavidad. La ventana del programa es la de ``estudio/``; el cálculo
vive en ``simulacion``, ``escenario``, ``escenarios`` y ``flujo``, sin Qt.

Página del horno con la cavidad 3D (``PaginaHorno``): el escenario (planta, cargas, desgaste, piquera, hidráulica, basculado),
las pestañas «Colada» (las cuatro series en el tiempo), «Corte» (el horno inclinado en el instante elegido), «Límites»
(toneladas límite por ángulo), «Comparar» y «Mapas», y el resultado con sus avisos.
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import matplotlib
import numpy as np
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure
from matplotlib.patches import Polygon, Rectangle
from PySide6.QtCore import Qt
from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import (QApplication, QCheckBox, QDoubleSpinBox, QFileDialog, QHBoxLayout,
                               QLabel, QLineEdit, QMessageBox, QPushButton, QScrollArea, QSlider, QTabWidget,
                               QVBoxLayout, QWidget)

from .horno3d import cavidad_general as cg
from .horno3d.desgaste import Desgaste
from .interfaz import tema, tema_qt
from .interfaz.widgets import Selector, boton
from .ventana_formulario import botonera, columna_derecha, con_barra, escala, formulario, nota_sin_comparar, rotulos_que_se_arrastran, tabla_de_detalle
from .rutas import raiz
from . import FORMATO_ESCENARIO, VERSION_MODELO
from .datos import cargar, plantas_con_datos
from .escenario import abrir, correr, planta_de
from .reporte import AVISO, escribir_csv, escribir_excel, escribir_pdf, filas_de_resultado
from .ventana_tiempo import colores

NOMBRE_APP = "TapFlow"          # nombre del programa (decisión del usuario del 2026-11-24)
RAIZ = raiz()
RECURSOS = RAIZ / "modelo_vaciado" / "interfaz" / "recursos"
P = tema.PALETA


def aplicacion_qt() -> QApplication:
    qapp = QApplication.instance()
    if qapp is None:
        QGuiApplication.setHighDpiScaleFactorRoundingPolicy(Qt.HighDpiScaleFactorRoundingPolicy.PassThrough)
        qapp = QApplication(sys.argv[:1])
        qapp.setApplicationName(NOMBRE_APP)
        qapp.setApplicationVersion(VERSION_MODELO)
    return qapp


def _numero(minimo, maximo, valor, paso=1.0, decimales=0, sufijo="") -> QDoubleSpinBox:
    s = QDoubleSpinBox()
    s.setRange(minimo, maximo)
    s.setDecimals(decimales)
    s.setSingleStep(paso)
    s.setValue(valor)
    s.setSuffix(sufijo)
    s.setKeyboardTracking(False)
    s.setAlignment(Qt.AlignmentFlag.AlignRight)
    return s


def vestir(ax) -> None:
    """Los colores del tema en las marcas y la rejilla de unos ejes. Matplotlib crea las marcas al dibujar, ya fuera de
    ``rc_context``: sin esto salen negras, ilegibles sobre el tema oscuro."""
    ax.tick_params(color=P.get("EJES", P["TEXTO_3"]), labelcolor=P["TEXTO_3"], grid_color=P["BORDE"], grid_linewidth=0.6,
                   grid_alpha=0.7)
    ax.set_axisbelow(True)


class Lienzo(FigureCanvasQTAgg):
    def __init__(self, filas=1, columnas=1):
        with matplotlib.rc_context(tema.estilo_matplotlib()):
            self.figura = Figure(figsize=(8, 5), layout="constrained")
            self.ejes = np.atleast_1d(self.figura.subplots(filas, columnas, sharex=filas > 1)).ravel()
        super().__init__(self.figura)

    def limpiar(self):
        for ax in self.figura.axes:
            if not any(ax is e for e in self.ejes):
                ax.remove()                     # un segundo eje («twinx») de un dibujo anterior
        for ax in self.ejes:
            ax.clear()
            vestir(ax)


class PaginaHorno(QWidget):
    """Vaciado del horno por la piquera."""

    def __init__(self, ruta_escenario: Path | str | None = None):
        super().__init__()
        self.resultado = None
        self.escenario_corrido: dict | None = None
        self.comparados: list = []          # (nombre, Resultado)
        self.observadores: list = []        # funciones que reciben la página tras cada cálculo (indicadores de la cabecera)
        self.esta_obsoleto = False
        self.tiene_avisos = False           # el último cálculo falló o dejó un aviso
        from PySide6.QtCore import QTimer

        self._reloj = QTimer(self)            # recálculo 700 ms después del último cambio (el cálculo tarda unos 0,6 s)
        self._reloj.setSingleShot(True)
        self._reloj.setInterval(700)
        self._reloj.timeout.connect(self.calcular)
        self._cargando = False
        self._armar()
        if ruta_escenario:
            self.poner_escenario(abrir(ruta_escenario))
        else:
            self._valores_de_la_planta()
        self.calcular()

    # -- construcción --------------------------------------------------------------------------------------------------------
    def _armar(self):
        fila = QHBoxLayout(self)

        # izquierda: el escenario
        panel = QWidget()
        col = QVBoxLayout(panel)
        col.setContentsMargins(8, 8, 22, 8)
        self.nombre = QLineEdit("Escenario")
        self.planta = Selector()
        self.planta.addItems(plantas_con_datos())
        self.acero_inicial = _numero(1, 2000, 450, 5, 0, " t")
        self.acero_final = _numero(0, 2000, 150, 5, 0, " t")
        self.escoria = _numero(0, 200, 0, 1, 0, " t")
        f = formulario(col, "Colada")
        f.addRow("Nombre", self.nombre)
        f.addRow("Planta", self.planta)
        f.addRow("Acero inicial", self.acero_inicial)
        f.addRow("Acero final (talón)", self.acero_final)
        f.addRow("Escoria", self.escoria)

        self.pared = _numero(0, 100, 0, 5, 1, " %")
        self.piso = _numero(0, 100, 0, 5, 1, " %")
        f = formulario(col, "Desgaste")
        f.addRow("Pared", self.pared)
        f.addRow("Piso", self.piso)

        self.diametro = _numero(50, 500, 200, 5, 0, " mm")
        self.acortamiento = _numero(0, 1000, 0, 10, 0, " mm")
        f = formulario(col, "Piquera")
        f.addRow("Diámetro", self.diametro)
        f.addRow("Boca más abajo", self.acortamiento)
        self.acortamiento.setToolTip("Lo que baja la boca del canal por el desgaste del bloque de la piquera")

        self.modo = Selector()
        self.modo.addItem("Coeficiente de descarga", "cd")
        self.modo.addItem("Pérdidas explícitas", "perdidas")
        self.referencia = Selector()
        self.referencia.addItem("la boca del canal", "boca")
        self.referencia.addItem("la salida del canal", "salida")
        self.cd = _numero(0.1, 1.5, 0.731, 0.005, 3)
        self.k_entrada = _numero(0, 5, 0.5, 0.05, 2)
        self.rugosidad = _numero(0.01, 20, 1.0, 0.1, 2, " mm")
        self.viscosidad = _numero(0.001, 0.05, 0.006, 0.0005, 4, " Pa·s")
        f = self._form_hidraulica = formulario(col, "Hidráulica")
        f.addRow("Modelo", self.modo)
        f.addRow("Carga medida hasta", self.referencia)
        f.addRow("C_d", self.cd)
        self.cd.setToolTip("Coeficiente de descarga: v = C_d·√(2gH)")
        f.addRow("Pérdida de entrada K", self.k_entrada)
        f.addRow("Rugosidad", self.rugosidad)
        f.addRow("Viscosidad del acero", self.viscosidad)

        self.tipo = Selector()
        self.tipo.addItem("Continuo: lo que permite el panel", "carga_segura")
        self.tipo.addItem("Por escalones", "escalones")
        self.tipo.addItem("Ángulo fijo", "fijo")
        self.pasos = QLineEdit("2:380, 5:292, 8:222, 11:173, 15:150")
        self.pasos.setToolTip("ángulo:toneladas hasta las que el horno se queda en ese ángulo, separados por comas")
        self.angulo_fijo = _numero(0, 45, 8, 0.5, 1, "°")
        self.velocidad = _numero(0.05, 20, 1.0, 0.1, 2, " °/s")
        self.instantaneo = QCheckBox("Instantáneo")
        f = self._form_basculado = formulario(col, "Basculado")
        f.addRow("Forma", self.tipo)
        self._rotulo_pasos = QLabel("Escalones, ángulo:toneladas")
        f.addRow(self._rotulo_pasos)
        f.addRow(self.pasos)                  # a todo lo ancho: la lista no cabe en la columna de los valores
        f.addRow("Ángulo", self.angulo_fijo)
        f.addRow("Velocidad", self.velocidad)
        f.addRow("", self.instantaneo)

        rotulos_que_se_arrastran(panel)
        self.boton_calcular = boton("Calcular", self.calcular, "acento")
        col.addWidget(self.boton_calcular)
        self.boton_calcular.hide()                # la página se recalcula sola; F5 lo hace al momento
        col.addStretch(1)
        barra = QScrollArea()
        barra.setObjectName("Columna")
        barra.setWidget(panel)
        barra.setWidgetResizable(True)
        barra.setFixedWidth(escala(400))
        barra.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        fila.addWidget(barra)
        self.columna_datos = barra

        # centro: pestañas
        self.pestanas = QTabWidget()
        from .ventana_3d import Vista3D

        self.vista3d = Vista3D()
        self._malla3d = (None, None)            # (clave, MallaHorno)
        self._vista3d_sucia = True
        self.pestanas.addTab(self.vista3d, "Vista 3D")
        self.reproductor = self.vista3d.reproductor
        self.reproductor.cambio.connect(self._al_instante)
        self._corte_sucio = True
        self.pestanas.currentChanged.connect(lambda _i: (self._actualizar_vista3d(), self._actualizar_corte()))
        self.lienzo_colada = Lienzo(2, 2)
        self.pestanas.addTab(con_barra(self.lienzo_colada), "Colada")
        corte = QWidget()
        cv = QVBoxLayout(corte)
        self.lienzo_corte = Lienzo()
        self.instante = QSlider(Qt.Orientation.Horizontal)
        self.instante.setRange(0, 1000)
        self._i = 0                            # el instante dibujado en el corte
        self.instante.valueChanged.connect(self._mover_corte)
        self.rotulo_instante = QLabel()
        cv.addWidget(con_barra(self.lienzo_corte), 1)
        cv.addWidget(self.rotulo_instante)
        cv.addWidget(self.instante)
        self.pagina_corte = corte
        self.pestanas.addTab(corte, "Corte")
        self.lienzo_limites = Lienzo()
        self.pestanas.addTab(con_barra(self.lienzo_limites), "Límites")
        comparar = QWidget()
        kv = QVBoxLayout(comparar)
        self.lienzo_comparar = Lienzo(2, 2)
        kb = QHBoxLayout()
        b1, b2 = QPushButton("Añadir el escenario actual"), QPushButton("Vaciar la comparación")
        b1.clicked.connect(self.anadir_a_comparacion)
        b2.clicked.connect(self.vaciar_comparacion)
        kb.addWidget(b1)
        kb.addWidget(b2)
        kb.addStretch(1)
        kv.addLayout(kb)
        self.caja_comparar = con_barra(self.lienzo_comparar)
        self.sin_comparar = nota_sin_comparar()
        self.caja_comparar.hide()
        kv.addWidget(self.caja_comparar, 1)
        kv.addWidget(self.sin_comparar, 1)
        self.pestanas.addTab(comparar, "Comparar")
        self.pestanas.addTab(self._armar_mapas(), "Mapas")
        fila.addWidget(self.pestanas, 1)

        # derecha: resultado
        der = QWidget()
        dv = QVBoxLayout(der)
        self.titular = QLabel("—")
        self.titular.setObjectName("Titular")
        self.obsoleto = QLabel("Datos cambiados: se recalcula en un momento (F5 para hacerlo ya).")
        self.obsoleto.setObjectName("Obsoleto")
        self.obsoleto.setWordWrap(True)
        self.obsoleto.hide()
        self.subtitular = QLabel("")
        self.subtitular.setWordWrap(True)
        self.tabla = QLabel("")
        self.tabla.setTextFormat(Qt.TextFormat.RichText)
        self.tabla.setWordWrap(True)
        self.avisos = QLabel("")
        self.avisos.setWordWrap(True)
        self.avisos.setTextFormat(Qt.TextFormat.RichText)
        pie = QLabel(AVISO)
        pie.setWordWrap(True)
        pie.setStyleSheet(f"color: {P['AVISO']}; font-size: 11px;")
        self.rotulo_titular = QLabel("Tiempo de vaciado")
        dv.addWidget(self.rotulo_titular)
        dv.addWidget(self.titular)
        dv.addWidget(self.obsoleto)
        dv.addWidget(self.subtitular)
        dv.addWidget(self.tabla)
        dv.addWidget(self.avisos)
        dv.addStretch(1)
        self.botones_archivo = botonera(((("Abrir…", "Abrir un escenario (Ctrl+O)", self.abrir),
                                 ("Guardar…", "Guardar el escenario (Ctrl+S)", self.guardar)),
                                (("Excel…", "Exportar a Excel (Ctrl+E)", lambda: self.exportar("xlsx")),
                                 ("PDF…", "Exportar a PDF (Ctrl+P)", lambda: self.exportar("pdf")),
                                 ("CSV…", "Exportar la serie en CSV", lambda: self.exportar("csv")))))
        dv.addWidget(self.botones_archivo)
        dv.addWidget(pie)
        self.pie = pie
        self.columna_resultado = columna_derecha(der)
        fila.addWidget(self.columna_resultado)

        self.planta.currentIndexChanged.connect(self._valores_de_la_planta)
        for w in (self.modo, self.tipo):
            w.currentIndexChanged.connect(self._habilitar)
        self.instantaneo.toggled.connect(self._habilitar)
        self._habilitar()
        # un resultado que ya no corresponde a los datos en pantalla se marca y se recalcula 700 ms después del último cambio
        # (el cálculo con la cavidad tarda unos 0,6 s; la página del cálculo directo espera 250 ms)
        for w in (self.acero_inicial, self.acero_final, self.escoria, self.pared, self.piso, self.diametro, self.acortamiento,
                  self.cd, self.k_entrada, self.rugosidad, self.viscosidad, self.angulo_fijo, self.velocidad):
            w.valueChanged.connect(self._marcar_obsoleto)
        for w in (self.planta, self.modo, self.referencia, self.tipo):
            w.currentIndexChanged.connect(self._marcar_obsoleto)
        self.pasos.textChanged.connect(self._marcar_obsoleto)
        self.instantaneo.toggled.connect(self._marcar_obsoleto)

    def _marcar_obsoleto(self, *_):
        if self._cargando or self.resultado is None:
            return
        self.obsoleto.show()
        self.esta_obsoleto = True
        self._reloj.start()
        for f in self.observadores:
            f(self)

    def _armar_mapas(self) -> QWidget:
        """Pestaña «Mapas»: tiempo a ángulo fijo y tiempo por colada con el canal creciendo."""
        hoja = QWidget()
        v = QVBoxLayout(hoja)
        fila = QHBoxLayout()
        self.mapa_coladas = _numero(10, 2000, 150, 10, 0)
        self.mapa_crecimiento = _numero(0, 5, 0.3, 0.05, 2, " mm/colada")
        self.mapa_dmax = _numero(50, 500, 260, 5, 0, " mm")
        for texto, w in (("Coladas", self.mapa_coladas), ("Crecimiento del canal", self.mapa_crecimiento), ("Diámetro de cambio", self.mapa_dmax)):
            fila.addWidget(QLabel(texto))
            fila.addWidget(w)
        fila.addWidget(boton("Calcular los mapas", self.calcular_mapas, "acento"))
        fila.addStretch(1)
        v.addLayout(fila)
        nota = QLabel("El crecimiento del canal por colada no tiene dato de planta: el valor es un supuesto para ver la tendencia.")
        nota.setStyleSheet(f"color: {P['AVISO']}; font-size: 11px;")
        v.addWidget(nota)
        self.lienzo_mapas = Lienzo(1, 2)
        v.addWidget(con_barra(self.lienzo_mapas), 1)
        self.mapa_resultado = None
        return hoja

    def calcular_mapas(self) -> bool:
        from . import mapa

        try:
            e = self.escenario()
            QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
            try:
                angulos = mapa.por_angulo(e, dt=1.0)
                coladas = mapa.por_colada(e, int(self.mapa_coladas.value()), self.mapa_crecimiento.value(),
                                          diametro_maximo=self.mapa_dmax.value(), cada=max(1, int(self.mapa_coladas.value()) // 60), dt=1.0)
            finally:
                QApplication.restoreOverrideCursor()
        except Exception as error:  # noqa: BLE001
            QMessageBox.warning(self, NOMBRE_APP, f"No se pudieron calcular los mapas.\n{error}")
            return False
        self.mapa_resultado = (angulos, coladas)
        with matplotlib.rc_context(tema.estilo_matplotlib()):
            self.lienzo_mapas.limpiar()
            ax = self.lienzo_mapas.ejes[0]
            ok = [f for f in angulos if f.llega and not f.invade_panel]
            mal = [f for f in angulos if f.llega and f.invade_panel]
            ax.plot([f.angulo for f in angulos if f.llega], [f.tiempo for f in angulos if f.llega], color=P["TINTA"], lw=1.5)
            ax.plot([f.angulo for f in ok], [f.tiempo for f in ok], "o", color=P["CORRECTO"], label="respeta el panel")
            ax.plot([f.angulo for f in mal], [f.tiempo for f in mal], "o", color=P["ALARMA"], label="el baño inicial invade el panel")
            for f in angulos:
                if not f.llega:
                    ax.annotate(f"quedan {f.queda:.0f} t", (f.angulo, f.tiempo), fontsize=7, color=P["ALARMA"])
            if self.resultado is not None:
                ax.axhline(self.resultado.tiempo, color=P["ACENTO"], ls="--", lw=1)
                ax.annotate(f"escenario: {self.resultado.tiempo:.0f} s", (0, self.resultado.tiempo), xytext=(4, 3),
                            textcoords="offset points", color=P["ACENTO"], fontsize=8)
            ax.set_xlabel("ángulo fijo, grados")
            ax.set_ylabel("tiempo de vaciado, s")
            ax.set_title("Tiempo a ángulo fijo", loc="left")
            ax.legend(loc="upper right")
            ax = self.lienzo_mapas.ejes[1]
            ax.plot([c["colada"] for c in coladas], [c["tiempo_s"] for c in coladas], color=P["TINTA"], lw=1.8)
            ax2 = ax.twinx()
            ax2.plot([c["colada"] for c in coladas], [c["diametro"] for c in coladas], color=P["AVISO"], lw=1, ls="--")
            ax2.set_ylabel("diámetro del canal, mm", color=P["AVISO"])
            ax2.tick_params(color=P["AVISO"], labelcolor=P["AVISO"])
            ax2.grid(False)
            ax.set_xlabel("colada de la piquera")
            ax.set_ylabel("tiempo de vaciado, s")
            ax.set_title("Vida de la piquera (escenario)", loc="left")
        self.lienzo_mapas.draw_idle()
        return True

    def _habilitar(self):
        """Sólo quedan a la vista los datos que usa el modelo elegido."""
        cd = self.modo.currentData() == "cd"
        self._form_hidraulica.setRowVisible(self.cd, cd)
        for w in (self.k_entrada, self.rugosidad, self.viscosidad):
            self._form_hidraulica.setRowVisible(w, not cd)
        tipo = self.tipo.currentData()
        for w in (self._rotulo_pasos, self.pasos):
            self._form_basculado.setRowVisible(w, tipo == "escalones")
        self._form_basculado.setRowVisible(self.angulo_fijo, tipo == "fijo")
        self._form_basculado.setRowVisible(self.velocidad, not self.instantaneo.isChecked())

    def _valores_de_la_planta(self):
        """Al elegir planta: su piquera, su Cd, su velocidad y su colada nominal."""
        if self._cargando:
            return
        d = cargar(self.planta.currentText())
        self.diametro.setValue(d.piquera.diametro)
        self.cd.setValue(d.cd)
        self.velocidad.setValue(d.velocidad_basculado)
        self.angulo_fijo.setMaximum(d.angulo_maximo)

    # -- escenario ↔ controles ---------------------------------------------------------------------------------------------
    def escenario(self) -> dict:
        h = {"modo": self.modo.currentData(), "referencia": self.referencia.currentData()}
        if h["modo"] == "cd":
            h["cd"] = self.cd.value()
        else:
            h.update(k_entrada=self.k_entrada.value(), rugosidad=self.rugosidad.value(), viscosidad=self.viscosidad.value())
        b = {"tipo": self.tipo.currentData(), "velocidad": "instantaneo" if self.instantaneo.isChecked() else self.velocidad.value()}
        if b["tipo"] == "escalones":
            try:
                b["pasos"] = [[float(a), float(m)] for a, m in (par.split(":") for par in self.pasos.text().split(",") if par.strip())]
            except ValueError as error:
                raise ValueError("Los escalones se escriben como ángulo:toneladas separados por comas, por ejemplo 2:380, 5:292.") from error
            if not b["pasos"]:
                raise ValueError("Falta al menos un escalón.")
        if b["tipo"] == "fijo":
            b["angulo"] = self.angulo_fijo.value()
        if self.acero_final.value() >= self.acero_inicial.value():
            raise ValueError("El acero al final debe ser menor que el acero al inicio.")
        return {"formato": FORMATO_ESCENARIO, "nombre": self.nombre.text().strip() or "Escenario", "planta": self.planta.currentText(),
                "desgaste": {"pared": self.pared.value(), "piso": self.piso.value()},
                "acero_inicial_t": self.acero_inicial.value(), "acero_final_t": self.acero_final.value(), "escoria_t": self.escoria.value(),
                "piquera": {"diametro": self.diametro.value(), "acortamiento": self.acortamiento.value()},
                "hidraulica": h, "basculado": b}

    def poner_escenario(self, e: dict):
        self._cargando = True
        try:
            d = cargar(e["planta"])
            self.nombre.setText(e.get("nombre", "Escenario"))
            self.planta.setCurrentText(e["planta"])
            self.acero_inicial.setValue(e["acero_inicial_t"])
            self.acero_final.setValue(e["acero_final_t"])
            self.escoria.setValue(e.get("escoria_t", 0.0))
            self.pared.setValue(e.get("desgaste", {}).get("pared", 0.0))
            self.piso.setValue(e.get("desgaste", {}).get("piso", 0.0))
            p = e.get("piquera", {})
            self.diametro.setValue(p.get("diametro") or d.piquera.diametro)
            self.acortamiento.setValue(p.get("acortamiento", 0.0))
            h = e.get("hidraulica", {})
            self.modo.setCurrentIndex(self.modo.findData(h.get("modo", "cd")))
            self.referencia.setCurrentIndex(self.referencia.findData(h.get("referencia", "boca")))
            self.cd.setValue(h.get("cd", d.cd))
            self.k_entrada.setValue(h.get("k_entrada", 0.5))
            self.rugosidad.setValue(h.get("rugosidad", 1.0))
            self.viscosidad.setValue(h.get("viscosidad", 0.006))
            b = e.get("basculado", {})
            self.tipo.setCurrentIndex(self.tipo.findData(b.get("tipo", "carga_segura")))
            if "pasos" in b:
                self.pasos.setText(", ".join(f"{a:g}:{m:g}" for a, m in b["pasos"]))
            self.angulo_fijo.setValue(b.get("angulo", 8.0))
            v = b.get("velocidad", d.velocidad_basculado)
            self.instantaneo.setChecked(v in ("instantaneo", None))
            if v not in ("instantaneo", None):
                self.velocidad.setValue(float(v))
        finally:
            self._cargando = False
        self._habilitar()

    # -- cálculo y dibujo ---------------------------------------------------------------------------------------------------
    def calcular(self) -> bool:
        self._reloj.stop()
        try:
            e = self.escenario()
            QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
            try:
                r = correr(e)
            finally:
                QApplication.restoreOverrideCursor()
        except Exception as error:  # noqa: BLE001  (se muestra al usuario; la ventana sigue)
            self.titular.setText("—")
            self.subtitular.setText("")
            self.tabla.setText("")
            self.avisos.setText(f"<span style='color:{P['ALARMA']}'><b>No se pudo calcular.</b> {error}</span>")
            self.tiene_avisos = True
            for f in self.observadores:
                f(self)
            return False
        self.resultado, self.escenario_corrido = r, e
        self.obsoleto.hide()
        self.esta_obsoleto = False
        self.titular.setText(f"{r.tiempo:.0f} s")
        self.subtitular.setText(f"{r.tiempo / 60:.2f} min para {r.colado:.0f} t · caudal medio {r.caudal_medio * 60:.1f} t/min")
        self.tabla.setText(tabla_de_detalle(filas_de_resultado(r)[4:10]))
        self.tiene_avisos = bool(r.eventos) or not r.motivo_fin.startswith("se alcanzó")
        if r.eventos:
            self.avisos.setText("".join(f"<p style='color:{P['ALARMA']}'><b>Aviso a los {t:.0f} s.</b> {texto}</p>" for t, texto in r.eventos))
        else:
            self.avisos.setText(f"<span style='color:{P['CORRECTO']}'><b>Sin avisos.</b> El baño respeta el panel y la altura mínima sobre la boca.</span>"
                                if r.motivo_fin.startswith("se alcanzó") else f"<span style='color:{P['ALARMA']}'><b>{r.motivo_fin}.</b></span>")
        self._dibujar_series(self.lienzo_colada, [(r.nombre, r)])
        self._dibujar_limites()
        self._vista3d_sucia = True
        self.reproductor.poner(r)
        self._actualizar_vista3d()
        for f in self.observadores:
            f(self)
        return True

    def _mover_corte(self, valor: int):
        if self.resultado is not None:
            self._i = int(round(valor / 1000 * (len(self.resultado.t) - 1)))
            self._dibujar_corte()

    def _al_instante(self):
        """Otro instante u otro resultado en el reproductor: lleva el corte a él (se dibuja si está a la vista)."""
        n, self._i = len(self.reproductor.resultado.t) - 1, self.reproductor.i
        self.instante.blockSignals(True)
        self.instante.setValue(round(1000 * self.reproductor.i / n) if n > 0 else 0)
        self.instante.blockSignals(False)
        self._corte_sucio = True
        self._actualizar_corte()

    def _actualizar_corte(self):
        if self._corte_sucio and self.resultado is not None and self.pestanas.currentWidget() is self.pagina_corte:
            self._corte_sucio = False
            self._dibujar_corte()

    def tiempo_texto(self) -> str:
        if self.resultado is None:
            return "—"
        t = self.resultado.tiempo
        return f"{int(t // 60)} min {int(round(t % 60)):02d} s"

    def _actualizar_vista3d(self):
        """Lleva el último resultado a la «Vista 3D» si está a la vista (la malla de la cavidad se reutiliza mientras no cambien
        la planta, el desgaste ni la piquera)."""
        if not self._vista3d_sucia or self.resultado is None or self.pestanas.currentWidget() is not self.vista3d:
            return
        from . import vista3d as v3
        from .horno3d import niveles

        e, c = self.escenario_corrido, self.resultado.contexto
        g = e.get("desgaste", {})
        clave = (e["planta"], g.get("pared", 0.0), g.get("piso", 0.0), c.piquera, c.diametro)
        if self._malla3d[0] != clave:
            cav = niveles.cavidad_de(planta_de(e["planta"]), Desgaste(g.get("pared", 0.0), g.get("piso", 0.0)))
            self._malla3d = (clave, v3.malla_de(cav, c.piquera, c.diametro))
        self._vista3d_sucia = False
        self.vista3d.poner(self.resultado, self._malla3d[1])

    def _dibujar_series(self, lienzo: Lienzo, lista):
        with matplotlib.rc_context(tema.estilo_matplotlib()):
            lienzo.limpiar()
            paneles = (("masa", 1, "acero en el horno, t"), ("angulo", 1, "ángulo de basculado, grados"),
                       ("altura", 1, "acero sobre la boca, mm"), ("caudal", 60, "caudal, t/min"))
            for ax, (campo, factor, rotulo) in zip(lienzo.ejes, paneles):
                for i, (nombre, r) in enumerate(lista):
                    ax.plot(r.t / 60, getattr(r, campo) * factor, color=colores()[i % len(colores())], lw=1.8,
                            label=f"{nombre} ({r.tiempo / 60:.1f} min)")
                ax.set_ylabel(rotulo)
                ax.set_ylim(bottom=0)
            if lista:
                c = lista[0][1].contexto
                lienzo.ejes[2].axhline(c.altura_minima, color=P["ALARMA"], lw=1, ls="--")
                lienzo.ejes[2].annotate(f"altura mínima {c.altura_minima:.0f} mm", (0, c.altura_minima), xytext=(4, 3),
                                        textcoords="offset points", color=P["ALARMA"], fontsize=8)
                if len(lista) > 1:
                    lienzo.ejes[0].legend(loc="lower left", fontsize=7.5)
            for ax in lienzo.ejes[2:]:
                ax.set_xlabel("tiempo, min")
        lienzo.draw_idle()

    def _dibujar_limites(self):
        r = self.resultado
        c = r.contexto
        angulos = np.arange(0.0, cargar(self.escenario_corrido["planta"]).angulo_maximo + 0.01, 0.5)
        with matplotlib.rc_context(tema.estilo_matplotlib()):
            self.lienzo_limites.limpiar()
            ax = self.lienzo_limites.ejes[0]
            if c.panel is not None:
                ax.plot(angulos, [c.carga_segura(a) for a in angulos], color=P["AVISO"], lw=2, label=f"carga segura: baño a {c.distancia_panel:g} mm del panel")
            ax.plot(angulos, [c.carga_minima(a) for a in angulos], color=P["ALARMA"], lw=2, label=f"carga mínima: {c.altura_minima:.0f} mm de acero sobre la boca")
            ax.plot(angulos, [c.no_drenable(a) for a in angulos], color=P["TEXTO_3"], lw=1.5, ls="--", label="acero que no puede salir")
            ax.plot(r.angulo, r.masa, color=P["TINTA"], lw=2.2, label="esta colada")
            ax.set_xlabel("ángulo de basculado, grados")
            ax.set_ylabel("toneladas de acero en el horno")
            ax.set_ylim(bottom=0)
            ax.legend(loc="upper right")
            ax.set_title("La colada debe quedar entre la carga segura y la carga mínima", loc="left")
        self.lienzo_limites.draw_idle()

    def _dibujar_corte(self):
        r, e = self.resultado, self.escenario_corrido
        if r is None:
            return
        i = min(len(r.t) - 1, self._i)
        ang, c = float(r.angulo[i]), r.contexto
        planta = planta_de(e["planta"])
        g = e.get("desgaste", {})
        contorno = cg.contorno_en_el_eje(planta, Desgaste(g.get("pared", 0.0), 0.0))
        if g.get("piso", 0.0) > 0.0:        # el fondo gastado, perpendicular a su superficie (como la cavidad)
            u = cg.retroceso_piso(planta, Desgaste(0.0, g["piso"]))
            x = contorno[:, 0]
            dentro = (x > x.min() + 1) & (x < x.max() - 1) & (np.abs(np.gradient(contorno[:, 1], np.maximum(np.gradient(x), 1e-6))) < 5)
            contorno[dentro, 1] = cg.piso_gastado(planta, x[dentro], np.zeros(dentro.sum()), cg.leer_ajuste(planta), u)
        t = math.radians(ang)
        giro = lambda x, y: (x * math.cos(t) - y * math.sin(t), x * math.sin(t) + y * math.cos(t))  # noqa: E731
        gx, gy = giro(contorno[:, 0], contorno[:, 1])
        xb, yb = c.piquera.x, c.piquera.y_boca
        bx, by = giro(xb, yb)
        nivel = by + float(r.altura[i])
        with matplotlib.rc_context(tema.estilo_matplotlib()):
            self.lienzo_corte.limpiar()
            ax = self.lienzo_corte.ejes[0]
            cavidad = Polygon(np.column_stack([gx, gy]), closed=True, fc="none", ec="none")
            ax.add_patch(cavidad)
            acero = Rectangle((gx.min() - 500, gy.min() - 3000), np.ptp(gx) + 1000, nivel - gy.min() + 3000, fc=P["ACERO_LIQUIDO"], ec="none")
            ax.add_patch(acero)
            acero.set_clip_path(cavidad)
            ax.plot(gx, gy, color=P["CORAZA"], lw=2)
            cx, cy = giro(np.array([xb - c.diametro / 2, xb - c.diametro / 2, xb + c.diametro / 2, xb + c.diametro / 2]),
                          np.array([yb, c.piquera.y_salida, c.piquera.y_salida, yb]))
            ax.plot(cx, cy, color=P["TEXTO_3"], lw=1.2)
            ax.plot([bx], [by], "o", color=P["ALARMA"], ms=6)
            ax.annotate("boca de la piquera", (bx, by), xytext=(-16, -8), textcoords="offset points", ha="right",
                        va="top", color=P["ALARMA"], fontsize=9)
            ax.plot([gx.min() - 700, bx], [by, by], color=P["ALARMA"], lw=0.8, ls=":")
            ax.plot([gx.min() - 500, gx.min() - 500], [by, nivel], color=P["ACERO_TEXTO"], lw=1.5)
            ax.annotate(f"{r.altura[i]:.0f} mm", (gx.min() - 500, 0.5 * (by + nivel)), xytext=(-10, 0), textcoords="offset points",
                        ha="right", va="center", color=P["ACERO_TEXTO"], fontsize=10)
            if c.panel is not None:
                px, py = giro(*c.panel)
                ax.plot([px], [py], "s", color=P["AVISO"], ms=6)
                ax.annotate("esquina del panel refrigerado", (px, py), xytext=(8, 0), textcoords="offset points", va="center",
                            color=P["AVISO"], fontsize=9)
            ax.set_aspect("equal")
            ax.set_xlim(gx.min() - 1800, gx.max() + 600)
            ax.set_ylim(min(cy.min(), gy.min()) - 300, gy.max() + 300)
            ax.set_axis_off()
            ax.set_title(f"Corte por el eje, la piquera a la izquierda — {ang:.1f}°, {r.masa[i]:.0f} t en el horno", loc="left")
        self.rotulo_instante.setText(f"Instante: {r.t[i]:.0f} s de {r.tiempo:.0f} s  ·  caudal {r.caudal[i] * 60:.1f} t/min  ·  "
                                     "● boca de la piquera   ■ esquina del panel refrigerado")
        self.lienzo_corte.draw_idle()

    # -- comparación --------------------------------------------------------------------------------------------------------
    def anadir_a_comparacion(self):
        if self.resultado is not None:
            self.comparados.append((self.resultado.nombre, self.resultado))
            self._dibujar_comparacion()

    def vaciar_comparacion(self):
        self.comparados.clear()
        self._dibujar_comparacion()

    def _dibujar_comparacion(self):
        self.caja_comparar.setVisible(bool(self.comparados))
        self.sin_comparar.setVisible(not self.comparados)
        self._dibujar_series(self.lienzo_comparar, self.comparados)

    # -- archivos -----------------------------------------------------------------------------------------------------------
    def abrir(self):
        ruta, _ = QFileDialog.getOpenFileName(self, "Abrir escenario de vaciado", str(RAIZ / "ejemplos" / "horno_cavidad_3d"), "Escenario (*.json)")
        if ruta:
            self.abrir_ruta(ruta)

    def abrir_ruta(self, ruta) -> bool:
        try:
            self.poner_escenario(abrir(ruta))
        except Exception as error:  # noqa: BLE001
            QMessageBox.warning(self, NOMBRE_APP, f"No se pudo abrir el escenario.\n{error}")
            return False
        return self.calcular()

    def guardar(self):
        ruta, _ = QFileDialog.getSaveFileName(self, "Guardar escenario de vaciado", "escenario_vaciado.json", "Escenario (*.json)")
        if ruta:
            self.guardar_en(ruta)

    def guardar_en(self, ruta):
        Path(ruta).write_text(json.dumps(self.escenario(), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    def exportar(self, tipo: str):
        if self.resultado is None:
            return
        filtro = {"xlsx": "Excel (*.xlsx)", "pdf": "PDF (*.pdf)", "csv": "CSV (*.csv)"}[tipo]
        ruta, _ = QFileDialog.getSaveFileName(self, "Exportar", f"vaciado.{tipo}", filtro)
        if ruta:
            try:
                self.exportar_en(ruta)
            except Exception as error:  # noqa: BLE001
                QMessageBox.warning(self, NOMBRE_APP, f"No se pudo escribir el archivo.\n{error}")

    def exportar_en(self, ruta):
        """Exporta el último escenario calculado según la extensión (.xlsx, .pdf o .csv)."""
        ruta = Path(ruta)
        if ruta.suffix.lower() == ".xlsx":
            escribir_excel(self.escenario_corrido, self.resultado, ruta)
        elif ruta.suffix.lower() == ".pdf":
            escribir_pdf(self.escenario_corrido, self.resultado, ruta)
        else:
            escribir_csv(self.resultado, ruta)


def indicadores_de(pagina) -> tuple[list[tuple[str, str]], str]:
    """((rótulo, valor) × 4, estado) de lo que la cabecera muestra de la página activa. Estado: «ok», «obsoleto» o «error»."""
    p = pagina
    r = p.resultado
    vacio = [("Tiempo de vaciado", "—"), ("Caudal medio", "—"), ("Acero vaciado", "—"), ("Comprobación", "—")]
    if r is None:
        return vacio, "error"
    estado = "obsoleto" if getattr(p, "esta_obsoleto", False) else ("error" if "No se pudo" in p.avisos.text() else "ok")
    if isinstance(p, PaginaHorno):
        return [("Tiempo de vaciado", p.tiempo_texto()), ("Caudal medio", f"{r.caudal_medio * 60:.1f} t/min"),
                ("Acero vaciado", f"{r.colado:.0f} t"), ("Ángulo final", f"{r.angulo[-1]:.1f}°")], estado
    from .flujo import torricelli

    t = torricelli(r.config)
    return [("Tiempo de vaciado", p.tiempo_texto()), ("Caudal medio", f"{r.caudal_medio * 60:.1f} t/min"),
            ("Acero vaciado", f"{r.colado:.1f} t"), ("Solución de Torricelli", f"{t / 60:.1f} min" if t else "no aplica")], estado


_HILO_PRECALENTADO = None


def precalentar() -> None:
    """Arma en segundo plano, una sola vez por proceso, la tabla de niveles del horno de cada planta con datos de vaciado (lo
    que hace lenta la primera visita a la vista con la cavidad 3D)."""
    global _HILO_PRECALENTADO
    if _HILO_PRECALENTADO is not None:
        return
    import threading

    def trabajo():
        from .escenario import tabla_de

        for planta in plantas_con_datos():
            try:
                tabla_de(planta, cargar(planta))
            except Exception:  # noqa: BLE001  (si falla aquí, fallará con su mensaje al abrir la vista)
                pass

    _HILO_PRECALENTADO = threading.Thread(target=trabajo, name="precalentado", daemon=True)
    _HILO_PRECALENTADO.start()


def preparar(qapp) -> str:
    """Aplica la paleta base de TapFlow (sin tema) a la aplicación y devuelve la hoja de estilo; la usan las páginas sueltas,
    como la de la secuencia de colada continua."""
    tema.restablecer()
    return tema_qt.aplicar(qapp)
