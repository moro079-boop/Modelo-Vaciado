"""La ventana de TapFlow, «Estudio»: el vaciado al centro, los datos a la izquierda y el resultado a la derecha.

Tiene dos reglas: cada comando tiene un solo botón en pantalla (el menú es la lista completa, con sus atajos) y cada cifra se lee
en un solo lugar.

- **Barra de herramientas** (izquierda): qué se vacía (Horno u Olla), qué se mira (Vaciado, Análisis o Comparar) y los archivos.
- **Datos:** las secciones del escenario; las de uso menos frecuente abren plegadas, con un resumen de sus valores.
- **Centro:** el nombre del escenario, las tres cifras del resultado, el dibujo (3D, corte, esquema o gráficas) y la línea de
  tiempo, que lleva todo a un mismo instante. Un aviso del cálculo aparece en una franja sobre el dibujo.
- **Resultado** (derecha): las series en el tiempo con su valor en el instante mostrado y el detalle del cálculo.

El cálculo y las páginas están en ``ventana_tiempo.PaginaTiempo`` y ``ventana.PaginaHorno``: esta ventana reparte sus partes.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from PySide6.QtCore import QSettings, QSize, Qt, QTimer
from PySide6.QtGui import QAction, QActionGroup, QKeySequence
from PySide6.QtWidgets import (QApplication, QDockWidget, QFileDialog, QFormLayout, QHBoxLayout, QLabel, QMainWindow, QMenu,
                               QMessageBox, QStackedWidget, QToolBar, QToolButton, QVBoxLayout, QWidget)

from .. import VERSION_MODELO
from .. import escenarios as es
from ..interfaz import tema, tema_qt
from ..reporte_tiempo import AVISO
from ..rutas import raiz
from ..ventana import FORMATO_ESCENARIO, NOMBRE_APP, Lienzo, PaginaHorno, aplicacion_qt, indicadores_de, precalentar
from ..ventana_tiempo import PaginaTiempo
from . import iconos, temas
from .piezas import LineaDeTiempo, Segmentos, Tendencias, vestir_datos

NOMBRE_VISTA = {"horno": "Horno simplificado", "horno3d": "Horno con cavidad 3D", "olla": "Olla con válvula deslizante"}
# Lo que enseña cada hoja de cada vista: (texto del selector, pestaña de la página).
HOJAS = {
    "horno": {"vaciado": (("Esquema", "Esquema"), ("Gráficas", "Vaciado")), "analisis": (("Sensibilidad", "Sensibilidad"),),
              "comparar": (("Comparar", "Comparar"),)},
    "horno3d": {"vaciado": (("3D", "Vista 3D"), ("Corte", "Corte"), ("Gráficas", "Colada")),
                "analisis": (("Límites", "Límites"), ("Mapas", "Mapas")), "comparar": (("Comparar", "Comparar"),)},
    "olla": {"vaciado": (("3D", "Vista 3D"), ("Esquema", "Esquema"), ("Gráficas", "Vaciado")),
             "analisis": (("Sensibilidad", "Sensibilidad"),), "comparar": (("Comparar", "Comparar"),)},
}
PLEGADAS = {"horno": (), "horno3d": ("Desgaste",), "olla": ("Hidráulica", "Distribuidor")}
SIN_BARRA = ("Esquema", "Corte")                     # dibujos a escala: la barra de la gráfica no les sirve
AJUSTES = (NOMBRE_APP, f"{NOMBRE_APP}-estudio")     # el nombre de los ajustes guardados no cambia


class VentanaEstudio(QMainWindow):
    def __init__(self, ruta_escenario: Path | str | None = None, nombre_tema: str = "oscuro"):
        super().__init__()
        self.nombre_tema = nombre_tema
        self.setWindowTitle(f"{NOMBRE_APP} {VERSION_MODELO}")
        self.icono_app = iconos.icono("reloj")
        self.icono_cargado = not self.icono_app.isNull()
        self.setWindowIcon(self.icono_app)
        self.paginas: dict = {}
        self.secciones: dict[str, list] = {}
        self._indices: dict[str, int] = {}
        self._clave = None
        self._hoja = "vaciado"
        self._dibujo: dict[tuple[str, str], int] = {}        # el dibujo elegido en cada hoja de cada vista
        self._horno = "horno"                                # la forma del horno que se usó por última vez
        self._analizado: dict = {}                           # el escenario de la última sensibilidad o mapa de cada vista

        e, vista = None, "horno"
        if ruta_escenario:
            e = es.abrir(ruta_escenario)
            if e.get("formato") == "lwd_eaf.vaciado.colada/1":
                raise ValueError("Los escenarios de la secuencia olla → distribuidor → moldes quedan fuera del alcance de la "
                                 "ventana; se corren con «python vaciado.py --colada».")
            vista = "horno3d" if e.get("formato") == FORMATO_ESCENARIO else ("olla" if e.get("tipo") == "olla_distribuidor" else "horno")
        self._ruta_3d = ruta_escenario if vista == "horno3d" else None

        self._armar_comandos()
        self._armar_menu()
        self._armar_barra()
        self._armar_centro()
        self._armar_paneles()
        self._agregar("horno", PaginaTiempo("horno_olla", Lienzo, e if vista == "horno" else None, compacta=True))
        self._agregar("olla", PaginaTiempo("olla_distribuidor", Lienzo, e if vista == "olla" else None, compacta=True))
        self.statusBar().addPermanentWidget(QLabel(f"{NOMBRE_APP} {VERSION_MODELO}"))
        self.statusBar().showMessage("Listo")
        self._estado_inicial = self.saveState()

        self.elegir(vista)
        self.setMinimumSize(1120, 680)
        self.resize(1440, 880)
        QTimer.singleShot(1500, precalentar)

    # -- construcción --------------------------------------------------------------------------------------------------------
    def _armar_comandos(self):
        """Todos los comandos: el botón y la entrada del menú de cada uno comparten la misma acción."""
        self.acciones: dict[str, QAction] = {}

        def A(clave, texto, ayuda, al_activar, atajo=None, icono=None, corto=None, alternable=False):
            a = QAction(texto, self)
            if icono:
                a.setIcon(iconos.icono(icono))
            if corto:
                a.setIconText(corto)
            if atajo:
                a.setShortcut(QKeySequence(atajo))
            tecla = f"&nbsp;&nbsp;{QKeySequence(atajo).toString()}" if atajo else ""
            a.setToolTip(f"<b>{texto}</b>{tecla}<br>{ayuda}")
            a.setStatusTip(ayuda)
            a.setCheckable(alternable)
            a.triggered.connect(lambda _=False: al_activar())
            self.addAction(a)
            self.acciones[clave] = a

        A("vista_horno", "Horno simplificado", "Horno → olla con tonelaje, altura metalostática y área de paso.",
          lambda: self.elegir("horno"), "Ctrl+1", alternable=True)
        A("vista_horno3d", "Horno con cavidad 3D", "Horno → olla con la cavidad de la planta, el basculado y los límites del panel.",
          lambda: self.elegir("horno3d"), "Ctrl+2", alternable=True)
        A("vista_olla", "Olla → distribuidor", "Vaciado de la olla por la válvula deslizante, con el nivel del distribuidor.",
          lambda: self.elegir("olla"), "Ctrl+3", "olla", "Olla", alternable=True)
        A("hoja_vaciado", "Vaciado", "El vaciado en el tiempo: dibujo, línea de tiempo y gráficas.",
          lambda: self.ver_hoja("vaciado"), "F2", "vaciado", alternable=True)
        A("hoja_analisis", "Análisis", "Qué pasa con el tiempo si cambian los datos: sensibilidad, límites y mapas.",
          lambda: self.ver_hoja("analisis"), "F3", "sensibilidad", alternable=True)
        A("hoja_comparar", "Comparar", "Varios escenarios en las mismas gráficas.",
          lambda: self.ver_hoja("comparar"), "F4", "comparar", alternable=True)
        for claves in (("vista_horno", "vista_horno3d", "vista_olla"), ("hoja_vaciado", "hoja_analisis", "hoja_comparar")):
            grupo = QActionGroup(self)
            for c in claves:
                grupo.addAction(self.acciones[c])
        A("abrir", "Abrir…", "Abre un escenario guardado o uno de los ejemplos.", lambda: self.abrir(), "Ctrl+O", "abrir", "Abrir")
        A("guardar", "Guardar…", "Guarda los datos en pantalla como escenario.", lambda: self.actual().guardar(), "Ctrl+S",
          "guardar", "Guardar")
        A("excel", "Libro de Excel…", "Resumen, datos con su estado y la serie, con gráficas.",
          lambda: self.actual().exportar("xlsx"), "Ctrl+E")
        A("pdf", "Informe en PDF…", "Resultado, datos con su estado y gráficas.", lambda: self.actual().exportar("pdf"), "Ctrl+P")
        A("csv", "Serie en CSV…", "La serie en el tiempo.", lambda: self.actual().exportar("csv"))
        A("imagen", "Imagen de lo que se ve…", "El dibujo o la gráfica en pantalla, como PNG.", self.exportar_imagen)
        A("copiar", "Copiar resumen", "Copia el resultado en texto, para pegarlo en un informe.", self.copiar_resumen, "Ctrl+Shift+C")
        A("salir", "Salir", "Cierra el programa.", self.close, "Ctrl+Q")
        A("calcular", "Calcular ahora", "Calcula sin esperar al recálculo automático.", lambda: self.actual().calcular(), "F5")
        A("restablecer", "Restablecer los valores", "Vuelve a los valores con que abre el escenario.", self._restablecer)
        A("reproducir", "Reproducir o pausar", "Recorre el vaciado en el tiempo.", self._reproducir, "Space")
        A("al_inicio", "Volver al inicio", "Lleva el vaciado a su comienzo.", self._al_inicio, "Home")
        A("comparar", "Añadir a la comparación", "Añade el resultado actual a los escenarios que se comparan.",
          self._anadir_a_comparacion, "Ctrl+D")
        A("vaciar", "Vaciar la comparación", "Quita todos los escenarios de la comparación.", lambda: self.actual().vaciar_comparacion())
        A("panel_datos", "Datos", "Muestra u oculta el panel de datos.", lambda: self._alternar_panel(self.panel_datos), "F7",
          alternable=True)
        A("panel_resultado", "Resultado", "Muestra u oculta el panel del resultado.",
          lambda: self._alternar_panel(self.panel_resultado), "F8", alternable=True)
        A("espacio", "Restablecer los paneles", "Devuelve los paneles a su sitio.", self.restablecer_espacio)
        A("tema", "Tema claro", "Cambia entre el tema oscuro y el claro.", self.alternar_tema, "Ctrl+Shift+T", alternable=True)
        self.acciones["tema"].setChecked(self.nombre_tema == "claro")
        A("ayuda", "Guía rápida", "Cómo se usa la ventana y sus atajos.", self.mostrar_ayuda, "F1")
        A("acerca", f"Acerca de {NOMBRE_APP}", "Versión, alcance y advertencia de los resultados.", self.acerca)

    def _armar_menu(self):
        barra = self.menuBar()
        exportar = self.menu_exportar = QMenu("Exportar", self)
        menus = (("&Archivo", ("abrir", "guardar", None, exportar, None, "salir")),
                 ("&Cálculo", ("calcular", "restablecer", None, "reproducir", "al_inicio", None, "comparar", "vaciar")),
                 ("&Ver", ("vista_horno", "vista_horno3d", "vista_olla", None, "hoja_vaciado", "hoja_analisis", "hoja_comparar", None,
                           "panel_datos", "panel_resultado", "espacio", None, "tema")),
                 ("A&yuda", ("ayuda", "acerca")))
        self._llenar(exportar, ("excel", "pdf", "csv", "imagen", None, "copiar"))
        for titulo, claves in menus:
            self._llenar(barra.addMenu(titulo), claves)

    def _llenar(self, menu: QMenu, claves):
        for c in claves:
            if c is None:
                menu.addSeparator()
            elif isinstance(c, QMenu):
                menu.addMenu(c)
            else:
                menu.addAction(self.acciones[c])

    def _armar_barra(self):
        barra = self.barra = QToolBar("Herramientas")
        barra.setObjectName("Herramientas")
        barra.setMovable(False)
        barra.setOrientation(Qt.Orientation.Vertical)
        barra.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
        barra.setIconSize(QSize(26, 26))
        barra.setContextMenuPolicy(Qt.ContextMenuPolicy.PreventContextMenu)
        # «Horno» lleva a la forma del horno que se usó por última vez; cuál es se elige arriba del panel de datos
        horno = QAction(iconos.icono("horno"), "Horno", self)
        horno.setCheckable(True)
        horno.setToolTip("<b>Horno → olla</b><br>Simplificado o con la cavidad 3D de la planta: se elige arriba de los datos.")
        horno.setStatusTip("Vaciado del horno (EAF) a la olla.")
        horno.triggered.connect(lambda _=False: self.elegir(self._horno))
        self.acciones["horno"] = horno
        exportar = QAction(iconos.icono("exportar"), "Exportar", self)
        exportar.setToolTip("<b>Exportar</b><br>Excel, PDF, CSV, imagen o el resumen en texto.")
        exportar.setMenu(self.menu_exportar)
        self.acciones["exportar"] = exportar
        for c in ("horno", "vista_olla", None, "hoja_vaciado", "hoja_analisis", "hoja_comparar", None, "abrir", "guardar", "exportar"):
            if c is None:
                barra.addSeparator()
            else:
                barra.addAction(self.acciones[c])
        for c in ("horno", "vista_olla", "hoja_vaciado", "hoja_analisis", "hoja_comparar", "abrir", "guardar", "exportar"):
            b = barra.widgetForAction(self.acciones[c])
            b.setFixedWidth(72)
            b.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        barra.widgetForAction(exportar).setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        self.addToolBar(Qt.ToolBarArea.LeftToolBarArea, barra)

    def _armar_centro(self):
        centro = QWidget()
        centro.setObjectName("Centro")
        centro.setFocusPolicy(Qt.FocusPolicy.StrongFocus)       # al abrir, el foco no cae en ningún campo
        v = QVBoxLayout(centro)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(0)
        cabecera = QWidget()
        h = QHBoxLayout(cabecera)
        h.setContentsMargins(20, 12, 20, 8)
        h.setSpacing(28)
        caja = QVBoxLayout()
        caja.setSpacing(0)
        fila = QHBoxLayout()
        fila.setSpacing(8)
        self.lectura_vista = QLabel()
        self.lectura_vista.setObjectName("LecturaVista")
        fila.addWidget(self.lectura_vista)
        insignia = QLabel("PRELIMINAR")
        insignia.setObjectName("Insignia")
        insignia.setToolTip(AVISO)
        fila.addWidget(insignia)
        fila.addStretch(1)
        caja.addLayout(fila)
        self.pila_nombre = QStackedWidget()
        self.pila_nombre.setFixedHeight(36)
        caja.addWidget(self.pila_nombre)
        caja.addStretch(1)
        h.addLayout(caja, 1)
        self.lecturas = []
        for i in range(3):
            caja = QVBoxLayout()
            caja.setSpacing(0)
            rotulo, valor = QLabel(), QLabel("—")
            rotulo.setObjectName("LecturaRotulo")
            valor.setObjectName("LecturaPrincipal" if i == 0 else "LecturaValor")
            caja.addWidget(rotulo)
            caja.addWidget(valor)
            h.addLayout(caja)
            self.lecturas.append((rotulo, valor))
        v.addWidget(cabecera)
        self.franja = QLabel()
        self.franja.setObjectName("Franja")
        self.franja.setWordWrap(True)
        self.franja.hide()
        v.addWidget(self.franja)
        fila = QHBoxLayout()
        fila.setContentsMargins(20, 4, 20, 4)
        self.selector = Segmentos()
        self.selector.elegido.connect(self.ver_dibujo)
        fila.addWidget(self.selector)
        fila.addStretch(1)
        v.addLayout(fila)
        self.lienzo = QStackedWidget()
        v.addWidget(self.lienzo, 1)
        self.linea = LineaDeTiempo()
        v.addWidget(self.linea)
        self.setCentralWidget(centro)
        centro.setFocus()

    def _armar_paneles(self):
        datos = QWidget()
        datos.setObjectName("Panel")
        v = QVBoxLayout(datos)
        v.setContentsMargins(0, 8, 0, 0)
        v.setSpacing(0)
        self.forma_horno = Segmentos(("Simplificado", "Cavidad 3D"), (
            "El horno como un recipiente simple: tonelaje, altura metalostática y talón", "El horno de la planta, con basculado y límites"))
        self.forma_horno.elegido.connect(lambda i: self.elegir(("horno", "horno3d")[i]))
        caja = self._caja_forma = QWidget()
        h = QHBoxLayout(caja)
        h.setContentsMargins(12, 2, 12, 4)
        h.addWidget(self.forma_horno, 1)
        v.addWidget(caja)
        self.pila_datos = QStackedWidget()
        v.addWidget(self.pila_datos, 1)
        datos.setMinimumWidth(286)
        self.panel_datos = self._dock("Datos", datos)
        self.addDockWidget(Qt.DockWidgetArea.LeftDockWidgetArea, self.panel_datos)

        resultado = QWidget()
        resultado.setObjectName("Panel")
        v = QVBoxLayout(resultado)
        v.setContentsMargins(14, 12, 14, 8)
        v.setSpacing(8)
        self.tendencias = Tendencias()
        v.addWidget(self.tendencias, 1)
        self.pila_resultado = QStackedWidget()
        v.addWidget(self.pila_resultado)
        resultado.setMinimumWidth(270)
        self.panel_resultado = self._dock("Resultado", resultado)
        self.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, self.panel_resultado)
        self.resizeDocks([self.panel_datos, self.panel_resultado], [292, 288], Qt.Orientation.Horizontal)

    def _dock(self, titulo: str, contenido: QWidget) -> QDockWidget:
        d = QDockWidget(titulo, self)
        d.setObjectName(titulo)
        d.setWidget(contenido)
        d.setFeatures(QDockWidget.DockWidgetFeature.DockWidgetMovable | QDockWidget.DockWidgetFeature.DockWidgetFloatable)
        d.a_la_vista = True                     # lo que eligió el usuario; «Análisis» y «Comparar» ocultan «Resultado» aparte
        return d

    def _agregar(self, clave: str, pagina):
        """Reparte las partes de una página: los datos a su panel, el nombre a la cabecera, los dibujos al centro y el detalle al
        panel «Resultado». Lo que la ventana ya tiene en otro sitio (botones de archivo, tiempo grande, controles) se oculta."""
        self.paginas[clave] = pagina
        for w in (pagina.botones_archivo, pagina.pie, pagina.titular, pagina.rotulo_titular, pagina.subtitular):
            w.hide()
        if hasattr(pagina, "obsoleto"):
            pagina.obsoleto.setMaximumHeight(0)           # la cifra principal en gris ya lo dice
        if hasattr(pagina, "boton_sensibilidad"):
            pagina.boton_sensibilidad.hide()              # se calcula al abrir «Análisis»
        if pagina.vista3d is not None:
            pagina.vista3d.controles.hide()
        for w in (pagina.instante, pagina.rotulo_instante):
            w.hide()
        for columna in (pagina.columna_datos, pagina.columna_resultado):
            columna.setMinimumWidth(0)
            columna.setMaximumWidth(16777215)
        self._llevar_nombre(pagina)
        self.secciones[clave] = vestir_datos(pagina.columna_datos, PLEGADAS[clave])
        detalle = pagina.columna_resultado.takeWidget()
        detalle.layout().setContentsMargins(0, 0, 0, 0)
        pagina.pestanas.tabBar().hide()
        pagina.pestanas.setDocumentMode(True)
        for i in range(pagina.pestanas.count()):
            for lienzo in pagina.pestanas.widget(i).findChildren(Lienzo):
                if getattr(lienzo, "barra", None) is not None:
                    lienzo.barra.setIconSize(QSize(16, 16))
                    lienzo.barra.setVisible(pagina.pestanas.tabText(i) not in SIN_BARRA)
        self._indices[clave] = self.lienzo.addWidget(pagina.pestanas)
        self.pila_datos.addWidget(pagina.columna_datos)
        self.pila_resultado.addWidget(detalle)
        pagina.reproductor.cambio.connect(lambda c=clave: self._al_instante(c))
        pagina.observadores.append(lambda _p, c=clave: self._actualizar_lectura() if c == self._clave else None)

    def _llevar_nombre(self, pagina):
        """El nombre del escenario pasa a ser el título de la cabecera, donde se edita."""
        for f in pagina.columna_datos.findChildren(QFormLayout):
            if f.indexOf(pagina.nombre) >= 0:
                rotulo = f.labelForField(pagina.nombre)
                f.removeWidget(pagina.nombre)
                f.removeWidget(rotulo)
                rotulo.hide()
                if not any(f.itemAt(i).widget() for i in range(f.count())):       # la sección sólo tenía el nombre
                    f.parentWidget().parentWidget().hide()
        pagina.nombre.setObjectName("Nombre")
        pagina.nombre.setToolTip("Nombre del escenario: se edita aquí")
        pagina.nombre.setFocusPolicy(Qt.FocusPolicy.ClickFocus)
        pagina.nombre.editingFinished.connect(pagina.nombre.clearFocus)
        if isinstance(pagina, PaginaHorno):
            pagina.nombre.editingFinished.connect(pagina._marcar_obsoleto)
        self.pila_nombre.addWidget(pagina.nombre)

    # -- vistas ---------------------------------------------------------------------------------------------------------------
    def actual(self):
        return self.paginas[self._clave]

    def elegir(self, clave: str):
        """Lleva la ventana a una vista: «horno» (simplificado), «horno3d» (cavidad de la planta) u «olla»."""
        if clave == "horno3d" and clave not in self.paginas:
            QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
            try:
                self._agregar("horno3d", PaginaHorno(self._ruta_3d))
            finally:
                QApplication.restoreOverrideCursor()
        if self._clave is not None and self._clave != clave:
            self.actual().reproductor.detener()
        self._clave = clave
        i = self._indices[clave]
        for pila in (self.lienzo, self.pila_datos, self.pila_resultado, self.pila_nombre):
            pila.setCurrentIndex(i)
        horno = clave != "olla"
        if horno:
            self._horno = clave
            self.forma_horno.marcar(0 if clave == "horno" else 1)
        self._caja_forma.setVisible(horno)
        self.acciones["horno"].setChecked(horno)
        self.acciones[f"vista_{clave}"].setChecked(True)
        self.acciones["restablecer"].setEnabled(isinstance(self.actual(), PaginaTiempo))
        self.linea.seguir(self.actual().reproductor)
        self._actualizar_lectura()
        self.ver_hoja(self._hoja)

    def ver_hoja(self, hoja: str):
        """«vaciado», «analisis» o «comparar» de la vista activa."""
        self._hoja = hoja
        self.acciones[f"hoja_{hoja}"].setChecked(True)
        dibujos = HOJAS[self._clave][hoja]
        self.selector.poner([d[0] for d in dibujos])
        self.selector.setVisible(len(dibujos) > 1)
        self.ver_dibujo(self._dibujo.get((self._clave, hoja), 0))

    def ver_dibujo(self, i: int):
        """El dibujo ``i`` de la hoja activa (3D, corte, esquema, gráficas…)."""
        self._dibujo[(self._clave, self._hoja)] = i
        self.selector.marcar(i)
        pestana = HOJAS[self._clave][self._hoja][i][1]
        self._ir_a_pestana(pestana)
        graficas = pestana in ("Vaciado", "Colada")
        self.linea.setVisible(self._hoja == "vaciado" and not graficas)
        for clave in ("reproducir", "al_inicio"):
            self.acciones[clave].setEnabled(self._hoja == "vaciado" and not graficas)
        self.tendencias.setVisible(not graficas)                # en «Gráficas» las mismas series ya están al centro, con sus ejes
        self.panel_resultado.setVisible(self.panel_resultado.a_la_vista and self._hoja == "vaciado")
        self.acciones["panel_resultado"].setEnabled(self._hoja == "vaciado")
        for d in (self.panel_datos, self.panel_resultado):
            self.acciones[f"panel_{'datos' if d is self.panel_datos else 'resultado'}"].setChecked(d.a_la_vista)
        self._analizar()

    def _ir_a_pestana(self, texto: str):
        p = self.actual().pestanas
        for i in range(p.count()):
            if p.tabText(i) == texto:
                p.setCurrentIndex(i)

    def _analizar(self):
        """Calcula la sensibilidad o los mapas al abrirlos, o si cambian los datos con ellos a la vista."""
        p = self.actual()
        estudio = {"Sensibilidad": "calcular_sensibilidad", "Mapas": "calcular_mapas"}.get(
            p.pestanas.tabText(p.pestanas.currentIndex()))
        if self._hoja != "analisis" or estudio is None or p.resultado is None or indicadores_de(p)[1] != "ok":
            return
        if self._analizado.get(self._clave) is not p.escenario_corrido:
            self._analizado[self._clave] = p.escenario_corrido
            getattr(p, estudio)()

    def _al_instante(self, clave: str):
        if clave == self._clave:
            self.tendencias.ir_a(self.actual().reproductor.i)

    def _series(self):
        """Las series del panel «Resultado»: (título, unidad, decimales, color, valores)."""
        p, r, P = self.actual(), self.actual().resultado, tema.PALETA
        acero, caudal, altura = P["ACERO_LIQUIDO"], P["ACENTO"], P["SERIE_2"]
        if isinstance(p, PaginaHorno):
            return [("Acero en el horno", "t", 0, acero, r.masa), ("Caudal", "t/min", 1, caudal, r.caudal * 60),
                    ("Acero sobre la boca", "mm", 0, altura, r.altura), ("Ángulo de basculado", "°", 1, P["SERIE_5"], r.angulo)]
        series = [("Acero en la olla" if self._clave == "olla" else "Acero en el horno", "t", 1, acero, r.masa), ("Caudal", "t/min", 1, caudal, r.caudal * 60),
                  ("Acero sobre el orificio", "mm", 0, altura, r.altura)]
        if not np.allclose(r.carga, r.altura):                   # sin caída ni contrapresión es la misma curva
            series.append(("Carga motriz", "mm", 0, P["SERIE_5"], r.carga))
        nivel = np.asarray(r.nivel_destino, dtype=float)
        if np.isfinite(nivel).all() and np.ptp(nivel) > 1.0:
            series.append(("Nivel del distribuidor", "mm", 0, P["SERIE_3"], nivel))
        return series

    def _actualizar_lectura(self):
        if self._clave is None:
            return
        p = self.actual()
        self.lectura_vista.setText(NOMBRE_VISTA[self._clave])
        filas, estado = indicadores_de(p)
        for i, ((rotulo, valor), (texto, cifra)) in enumerate(zip(self.lecturas, filas)):
            rotulo.setText(texto)
            valor.setText("—" if estado == "error" else cifra)
            if i == 0:
                nombre = "LecturaObsoleta" if estado != "ok" else "LecturaPrincipal"
                if valor.objectName() != nombre:
                    valor.setObjectName(nombre)
                    valor.style().unpolish(valor)
                    valor.style().polish(valor)
                valor.setToolTip({"obsoleto": "Los datos cambiaron: se recalcula en un momento.",
                                  "error": "No se pudo calcular: el motivo está en la franja."}.get(estado, ""))
        self.franja.setText(p.avisos.text() if p.tiene_avisos else "")
        self.franja.setVisible(p.tiene_avisos)
        p.avisos.setVisible(not p.tiene_avisos)
        if p.resultado is not None:
            self.tendencias.poner(p.resultado.t, self._series(), p.reproductor)
        self._analizar()

    # -- comandos -------------------------------------------------------------------------------------------------------------
    def abrir(self):
        """Abre un escenario de cualquier vista y lleva la ventana a la suya."""
        carpeta = {"horno": "horno_olla", "horno3d": "horno_cavidad_3d", "olla": "olla_distribuidor"}[self._clave]
        ruta, _ = QFileDialog.getOpenFileName(self, "Abrir escenario", str(raiz() / "ejemplos" / carpeta), "Escenario (*.json)")
        if ruta:
            self.abrir_ruta(ruta)

    def abrir_ruta(self, ruta) -> bool:
        try:
            e = es.abrir(ruta)
            if e.get("formato") == "lwd_eaf.vaciado.colada/1":
                raise ValueError("Es una secuencia olla → distribuidor → moldes: se corre con «python vaciado.py --colada».")
        except Exception as error:  # noqa: BLE001  (se muestra al usuario; la ventana sigue)
            QMessageBox.warning(self, NOMBRE_APP, f"No se pudo abrir el escenario.\n{error}")
            return False
        self.elegir("horno3d" if e.get("formato") == FORMATO_ESCENARIO else "olla" if e.get("tipo") == "olla_distribuidor" else "horno")
        return self.actual().abrir_ruta(ruta)

    def _restablecer(self):
        if isinstance(self.actual(), PaginaTiempo):
            self.actual().restablecer()

    def _anadir_a_comparacion(self):
        self.actual().anadir_a_comparacion()
        self.ver_hoja("comparar")

    def _reproducir(self):
        self.actual().reproductor.alternar()

    def _al_inicio(self):
        self.actual().reproductor.ir_a(0.0)

    def exportar_imagen(self):
        ruta, _ = QFileDialog.getSaveFileName(self, "Guardar la imagen", "vaciado.png", "Imagen (*.png)")
        if ruta:
            self.guardar_imagen(ruta)

    def guardar_imagen(self, ruta) -> bool:
        lienzos = [w for w in self.actual().pestanas.currentWidget().findChildren(FigureCanvasQTAgg) if not w.isHidden()]
        if not lienzos:
            return False
        lienzos[0].figura.savefig(ruta, dpi=200, facecolor=tema.PALETA["PAPEL"])
        return True

    def resumen_texto(self) -> str:
        p = self.actual()
        if p.resultado is None:
            return ""
        if isinstance(p, PaginaHorno):
            from ..reporte import resumen

            return resumen(p.resultado)
        from ..reporte_tiempo import texto

        return texto(p.escenario_corrido, p.resultado)

    def copiar_resumen(self):
        texto = self.resumen_texto()
        if texto:
            QApplication.clipboard().setText(f"{NOMBRE_APP} {VERSION_MODELO}. {AVISO}\n{texto}")
            self.statusBar().showMessage("Resumen copiado al portapapeles.", 4000)

    def _alternar_panel(self, panel: QDockWidget):
        panel.a_la_vista = not panel.a_la_vista
        panel.setVisible(panel.a_la_vista)
        self.ver_hoja(self._hoja)

    def restablecer_espacio(self):
        self.restoreState(self._estado_inicial)
        self.panel_datos.a_la_vista = self.panel_resultado.a_la_vista = True
        self.panel_datos.show()
        self.ver_hoja(self._hoja)

    def alternar_tema(self):
        cambiar_tema(self, "claro" if self.nombre_tema == "oscuro" else "oscuro")

    def mostrar_ayuda(self):
        QMessageBox.information(self, f"{NOMBRE_APP}: guía rápida", GUIA)

    def acerca(self):
        QMessageBox.about(self, NOMBRE_APP, f"<b>{NOMBRE_APP} {VERSION_MODELO}</b><br>Tiempo de vaciado del horno (EAF) a la olla y "
                          f"de la olla al distribuidor con las ecuaciones de flujo (balance de masa, Bernoulli y Torricelli)."
                          f"<br><br>{AVISO}")

    # -- sesión --------------------------------------------------------------------------------------------------------------
    def _paneles(self) -> str:
        return ",".join(n for n, d in (("datos", self.panel_datos), ("resultado", self.panel_resultado)) if d.a_la_vista)

    def _poner_paneles(self, texto: str):
        self.panel_datos.a_la_vista, self.panel_resultado.a_la_vista = "datos" in texto, "resultado" in texto
        self.panel_datos.setVisible(self.panel_datos.a_la_vista)
        self.ver_hoja(self._hoja)

    def recordar(self, ajustes: QSettings):
        ajustes.setValue("geometria", self.saveGeometry())
        ajustes.setValue("acomodo", self.saveState())           # «estado» era el de la ventana con cinta: no sirve aquí
        ajustes.setValue("paneles", self._paneles())
        ajustes.setValue("vista", self._clave)
        ajustes.setValue("tema", self.nombre_tema)

    def restaurar(self, ajustes: QSettings, vista: bool = True):
        if ajustes.value("geometria") is not None:
            self.restoreGeometry(ajustes.value("geometria"))
        if ajustes.value("acomodo") is not None:
            self.restoreState(ajustes.value("acomodo"))
        self._poner_paneles(str(ajustes.value("paneles", "datos,resultado")))
        if vista and ajustes.value("vista") in ("horno", "olla", "horno3d"):
            self.elegir(ajustes.value("vista"))


GUIA = """<b>Cómo se usa</b><br>
1. Elija a la izquierda qué se vacía: el horno o la olla. El horno puede ser simplificado o el de la planta, con su cavidad 3D.<br>
2. Cambie los datos. El resultado se actualiza solo.<br>
3. Lea el tiempo arriba, y mueva la línea de tiempo para ver el vaciado en cualquier instante.<br><br>
<b>Datos</b><br>
Arrastre el rótulo de un dato a izquierda o derecha para cambiar su valor (con Mayúsculas, de diez en diez; con Ctrl, de décima
en décima). La marca de color junto al rótulo es el estado del dato y su ayuda dice de dónde sale. Un clic en el título de una
sección la pliega.<br><br>
<b>Atajos</b><br>
Ctrl+1/2/3 horno simplificado, horno con cavidad 3D y olla · F2 vaciado · F3 análisis · F4 comparar · Espacio reproducir ·
Inicio volver al principio · F5 calcular · Ctrl+D añadir a la comparación · Ctrl+O abrir · Ctrl+S guardar · Ctrl+E Excel ·
Ctrl+P PDF · Ctrl+Shift+C copiar el resumen · F7 y F8 paneles · Ctrl+Shift+T tema."""


_VENTANAS: list = []


def preparar(qapp, nombre_tema: str) -> str:
    temas.aplicar(nombre_tema)
    return tema_qt.aplicar(qapp, 9.5) + temas.hoja()


def cambiar_tema(ventana: VentanaEstudio, nombre: str) -> VentanaEstudio:
    """Cierra la ventana y abre otra con el tema elegido, con los mismos escenarios, la misma vista y los paneles igual."""
    guardados, comparados = {}, {c: list(p.comparados) for c, p in ventana.paginas.items()}
    for clave in ventana.paginas:
        try:
            guardados[clave] = ventana.paginas[clave].escenario()
        except ValueError:
            guardados[clave] = None
    ventana.actual().reproductor.detener()
    estado, geometria, paneles = ventana.saveState(), ventana.saveGeometry(), ventana._paneles()
    vista, hoja_activa, dibujos = ventana._clave, ventana._hoja, dict(ventana._dibujo)
    hoja = preparar(aplicacion_qt(), nombre)
    nueva = VentanaEstudio(nombre_tema=nombre)
    for clave, e in guardados.items():
        if clave not in nueva.paginas:
            nueva.elegir(clave)                       # la página con la cavidad 3D se arma al primer uso
        pagina = nueva.paginas[clave]
        if e:
            pagina.poner_escenario(e if clave == "horno3d" else es.completar(e))
            pagina.calcular()
        if comparados[clave]:
            pagina.comparados = comparados[clave]
            pagina._dibujar_comparacion()
    nueva.setStyleSheet(hoja)
    nueva.restoreGeometry(geometria)
    nueva.restoreState(estado)
    nueva._hoja, nueva._dibujo = hoja_activa, dibujos
    nueva.elegir(vista)
    nueva._poner_paneles(paneles)
    nueva.show()
    _VENTANAS.append(nueva)
    ventana.close()
    return nueva


def probar_ventana(nombre_tema: str = "oscuro") -> int:
    """Abre la ventana, recorre vistas y pestañas, exporta y cierra. 0 si todo funcionó."""
    import tempfile
    import time

    try:
        qapp = aplicacion_qt()
        hoja = preparar(qapp, nombre_tema)
        inicio = time.perf_counter()
        v = VentanaEstudio(nombre_tema=nombre_tema)
        v.setStyleSheet(hoja)
        v.show()
        qapp.processEvents()
        apertura = time.perf_counter() - inicio
        for clave in ("horno", "horno3d", "olla"):
            v.elegir(clave)
            p = v.actual()
            for hoja, dibujos in HOJAS[clave].items():
                v.ver_hoja(hoja)
                for i in range(len(dibujos)):
                    v.ver_dibujo(i)
                    qapp.processEvents()
            v._anadir_a_comparacion()
            v.ver_hoja("vaciado")
            with tempfile.TemporaryDirectory() as carpeta:
                for ext in ("xlsx", "pdf", "csv"):
                    p.exportar_en(Path(carpeta) / f"{clave}.{ext}")
        tiempos = tuple(v.paginas[c].resultado.tiempo for c in ("horno", "horno3d", "olla"))
        icono = v.icono_cargado
        v.close()
        qapp.processEvents()
    except Exception as error:  # noqa: BLE001
        print(f"  NO: la ventana falló: {type(error).__name__}: {error}")
        return 1
    if not icono:
        print("  NO: el icono no se pudo dibujar")
        return 1
    print(f"  ok  ventana ({nombre_tema}) abierta en {apertura:.1f} s, calculada (horno {tiempos[0]:.0f} s; horno 3D "
          f"{tiempos[1]:.0f} s; olla {tiempos[2] / 60:.0f} min), exportada y cerrada")
    return 0


def main(ruta_escenario: str | None = None, nombre_tema: str | None = None) -> int:
    qapp = aplicacion_qt()
    ajustes = QSettings(*AJUSTES)
    nombre_tema = nombre_tema or str(ajustes.value("tema", "oscuro"))
    if nombre_tema not in temas.TEMAS:
        nombre_tema = "oscuro"
    hoja = preparar(qapp, nombre_tema)
    try:
        v = VentanaEstudio(ruta_escenario, nombre_tema)
    except ValueError as error:
        QMessageBox.warning(None, NOMBRE_APP, str(error))
        v = VentanaEstudio(nombre_tema=nombre_tema)
    v.restaurar(ajustes, vista=not ruta_escenario)
    v.setStyleSheet(hoja)
    v.show()
    _VENTANAS.append(v)
    qapp.aboutToQuit.connect(lambda: _VENTANAS[-1].recordar(ajustes))
    return qapp.exec()


__all__ = ["VentanaEstudio", "main", "probar_ventana", "cambiar_tema", "preparar", "tema"]
